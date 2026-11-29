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


def fingerprints(rcm_bytes, resources_bytes, basis):
    return {
        "rcm_sha256": hashlib.sha256(rcm_bytes).hexdigest(),
        "resources_sha256": hashlib.sha256(resources_bytes).hexdigest(),
        "digest_basis": basis,
    }


def canonical_fingerprints(rcm_data, auditors):
    return fingerprints(_canonical_bytes(rcm_data), _canonical_bytes(auditors), "canonical_json")


def validate_inputs(rcm_data, auditors):
    require(RCM, rcm_data, "RCM")
    require(RESOURCES, auditors, "Resources")
    seen_risks, seen_controls = set(), set()
    for risk_index, risk in enumerate(rcm_data["risks"]):
        pointer = f"RCM/risks/{risk_index}"
        risk_id = risk["risk_id"]
        if risk_id in seen_risks:
            raise ValueError(f"{pointer}/risk_id: duplicate risk ID {risk_id!r}")
        seen_risks.add(risk_id)
        risk_controls = set()
        for control_index, control in enumerate(risk["stage2"]["controls"]):
            control_id = control["control_id"]
            if control_id in seen_controls:
                raise ValueError(f"{pointer}/stage2/controls/{control_index}/control_id: duplicate control ID {control_id!r}")
            seen_controls.add(control_id)
            risk_controls.add(control_id)
        assessments = set()
        for assessment_index, assessment in enumerate(risk["stage3"].get("controls_it_assessment", [])):
            control_id = assessment["control_id"]
            location = f"{pointer}/stage3/controls_it_assessment/{assessment_index}/control_id"
            if control_id not in risk_controls:
                raise ValueError(f"{location}: assessment refers to a control outside this risk: {control_id!r}")
            if control_id in assessments:
                raise ValueError(f"{location}: duplicate IT assessment for {control_id!r}")
            assessments.add(control_id)

    names = set()
    for index, auditor in enumerate(auditors):
        name = auditor["name"].strip().casefold()
        if name in names:
            raise ValueError(f"Resources/{index}/name: duplicate auditor name {auditor['name']!r}")
        names.add(name)
