"""UC8 input and result contracts shared by the CLI and library entry point."""

import hashlib
import json
from math import isfinite
from pathlib import Path

from jsonschema import Draft7Validator

SCHEMA_DIR = Path(__file__).resolve().parent / "schemas"


def _schema(name):
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


RCM = Draft7Validator(_schema("uc7-rcm-input"), format_checker=Draft7Validator.FORMAT_CHECKER)
RESOURCES = Draft7Validator(_schema("resource-directory"))
BOUND_IT_ASSESSMENT = Draft7Validator({
    "required": ["system_name", "report_name", "ipe_validation_level", "itgc_dependency_type", "control_reliability"],
    "properties": {
        "system_name": {"type": "string"},
        "report_name": {"type": "string"},
        "control_reliability": {"enum": ["Reliable", "Partially Reliable", "Unreliable", "Not Assessed"]},
        "ipe_validation_level": {"enum": ["N/A", "None", "Weak", "Moderate", "Strong"]},
        "itgc_dependency_type": {"type": "array", "items": {"enum": ["Access", "Change", "Operations"]}},
    },
})
output_schema = _schema("work-program")
WORK_PROGRAM = Draft7Validator(output_schema)
ENTRY = Draft7Validator({"$ref": "#/definitions/planning_entry", "definitions": output_schema["definitions"]})


def require(validator, data, label):
    error = next(validator.iter_errors(data), None)
    if error is not None:
        pointer = "".join(f"/{str(part).replace('~', '~0').replace('/', '~1')}" for part in error.absolute_path)
        raise ValueError(f"{label}{pointer}: {error.message}")


def strict_json(text):
    def object_from_pairs(pairs):
        record = {}
        for key, value in pairs:
            if key in record:
                raise ValueError(f"duplicate JSON key {key!r}")
            record[key] = value
        return record

    def finite_number(text):
        value = float(text)
        if not isfinite(value):
            raise ValueError(f"JSON number is outside the supported range: {text}")
        return value

    def invalid_constant(text):
        raise ValueError(f"invalid JSON constant {text}")

    data = json.loads(text, object_pairs_hook=object_from_pairs, parse_constant=invalid_constant, parse_float=finite_number)
    try:
        json.dumps(data, ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("JSON contains an invalid Unicode scalar") from exc
    return data


def _canonical_bytes(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def fingerprints(rcm_bytes, resources_bytes, basis, *, context_bytes=None, assignment_policy_bytes=None):
    provenance = {
        "rcm_sha256": hashlib.sha256(rcm_bytes).hexdigest(),
        "resources_sha256": hashlib.sha256(resources_bytes).hexdigest(),
        "digest_basis": basis,
    }
    if context_bytes is not None:
        provenance["rcm_context_sha256"] = hashlib.sha256(context_bytes).hexdigest()
    if assignment_policy_bytes is not None:
        provenance["assignment_policy_sha256"] = hashlib.sha256(assignment_policy_bytes).hexdigest()
    return provenance


def canonical_fingerprints(rcm_data, auditors):
    return fingerprints(_canonical_bytes(rcm_data), _canonical_bytes(auditors), "canonical_json")


def validate_inputs(rcm_data, auditors):
    require(RCM, rcm_data, "RCM")
    require(RESOURCES, auditors, "Resources")
    bound = "uc6_evidence_binding" in rcm_data
    seen_risks = set()
    for risk_index, risk in enumerate(rcm_data["risks"]):
        pointer = f"RCM/risks/{risk_index}"
        risk_id = risk["risk_id"]
        if risk_id in seen_risks:
            raise ValueError(f"{pointer}/risk_id: duplicate risk ID {risk_id!r}")
        seen_risks.add(risk_id)
        if bound and not isinstance(risk["stage1"].get("uc6_generated", False), bool):
            raise ValueError(f"{pointer}/stage1/uc6_generated: expected a boolean")
        risk_controls = set()
        it_context_controls = {}
        for control_index, control in enumerate(risk["stage2"]["controls"]):
            control_id = control["control_id"]
            if control_id in risk_controls:
                raise ValueError(f"{pointer}/stage2/controls/{control_index}/control_id: duplicate control ID {control_id!r}")
            risk_controls.add(control_id)
            control_pointer = f"{pointer}/stage2/controls/{control_index}"
            if bound and not isinstance(control.get("it_dependent"), bool):
                raise ValueError(f"{control_pointer}/it_dependent: expected a boolean")
            if bound and (control.get("it_dependent") is True or risk["stage1"].get("uc6_generated") is True):
                procedure = control.get("how")
                if not isinstance(procedure, str) or not procedure.strip():
                    raise ValueError(f"{control_pointer}/how: missing control procedure")
                it_context_controls[control_id] = control["it_dependent"]
        assessments = set()
        for assessment_index, assessment in enumerate(risk["stage3"].get("controls_it_assessment", [])):
            control_id = assessment["control_id"]
            location = f"{pointer}/stage3/controls_it_assessment/{assessment_index}/control_id"
            if control_id not in risk_controls:
                raise ValueError(f"{location}: assessment refers to a control outside this risk: {control_id!r}")
            if control_id in assessments:
                raise ValueError(f"{location}: duplicate IT assessment for {control_id!r}")
            assessments.add(control_id)
            if control_id in it_context_controls:
                context_pointer = location.removesuffix("/control_id")
                require(BOUND_IT_ASSESSMENT, assessment, context_pointer)
                if it_context_controls[control_id] and not assessment["system_name"].strip():
                    raise ValueError(f"{context_pointer}/system_name: IT-dependent controls require a system name")
                if assessment["ipe_validation_level"] != "N/A" and not assessment["report_name"].strip():
                    raise ValueError(f"{context_pointer}/report_name: an IPE grade other than N/A requires a report name")
        if absent := it_context_controls.keys() - assessments:
            raise ValueError(f"{pointer}/stage3: missing bound IT assessment for {', '.join(sorted(absent))}")

    names = set()
    for index, auditor in enumerate(auditors):
        name = auditor["name"].strip().casefold()
        if name in names:
            raise ValueError(f"Resources/{index}/name: duplicate auditor name {auditor['name']!r}")
        names.add(name)


def validate_work_program(report):
    """Validate the report and correlate its counts, occurrence IDs and batch trace."""
    require(WORK_PROGRAM, report, "Work program")
    log = report["run_log"]
    rows = report["work_program"]
    request_ids = [row["source"]["request_id"] for row in rows]
    pointers = [row["source"]["rcm_pointer"] for row in rows]
    pairs = [(row["risk_id"], row["control_id"]) for row in rows]
    failed_rows = [row for row in rows if "error" in row]
    failed_requests = [row["source"]["request_id"] for row in failed_rows]
    failed_controls = list(dict.fromkeys(row["control_id"] for row in failed_rows))

    if report["expected_controls"] != len(rows) or any(len(set(values)) != len(rows) for values in (request_ids, pointers, pairs)):
        raise ValueError("Work program: expected occurrence count, request IDs, risks/controls or source pointers disagree")
    if [request["custom_id"] for request in log["requests"]] != request_ids:
        raise ValueError("Work program: trace requests do not match the ordered source occurrences")
    if report["failed_request_ids"] != failed_requests or report["failed_controls"] != failed_controls:
        raise ValueError("Work program: failed occurrence summaries do not match the error entries")
    status = "incomplete" if failed_rows or report["batch_issues"] else "complete"
    if report["run_status"] != status:
        raise ValueError("Work program: generation status does not match the error entries and batch issues")
    for key in ("mode", "scope_period", "run_status", "input_provenance", "batch_issues", "failed_controls", "failed_request_ids"):
        if report[key] != log[key]:
            raise ValueError(f"Work program: trace {key} does not match the report")

    if report.get("publication_generation") != log.get("publication_generation"):
        raise ValueError("Work program: publication generation differs between the report and trace")

    demo = report["mode"] == "demo"
    if demo:
        if any(log[field] is not None for field in ("api_entrypoint", "batch_id", "model")):
            raise ValueError("Work program: synthetic trace contains provider metadata")
    elif not log["api_entrypoint"] or not log["model"] or ((status == "complete" or log["responses"]) and not log["batch_id"]):
        raise ValueError("Work program: provider trace has incomplete batch identity")

    responses_by_id = {}
    for response in log["responses"]:
        responses_by_id.setdefault(response["custom_id"], []).append(response)
    if not report["batch_issues"] and set(responses_by_id) - set(request_ids):
        raise ValueError("Work program: unexpected trace responses require a batch issue")
    good_ids = set(request_ids) - set(failed_requests)
    for custom_id in good_ids:
        responses = responses_by_id.get(custom_id, [])
        if len(responses) != 1:
            raise ValueError(f"Work program: successful occurrence {custom_id!r} has no unique trace response")
        response = responses[0]
        if response["status"] != ("synthetic" if demo else "succeeded") or not response["raw_response"] or "error" in response:
            raise ValueError(f"Work program: successful occurrence {custom_id!r} has an unsuccessful trace response")
        missing_tokens = [response[key] is None for key in ("input_tokens", "output_tokens")]
        if missing_tokens != [demo, demo]:
            raise ValueError(f"Work program: successful occurrence {custom_id!r} has invalid token accounting")

    token_totals = {
        key: None if demo else sum(row[key] or 0 for row in log["responses"])
        for key in ("input_tokens", "output_tokens")
    }
    token_totals["total_tokens"] = None if demo else sum(token_totals.values())
    if log["token_totals"] != token_totals:
        raise ValueError("Work program: batch token totals do not match the recorded responses")
