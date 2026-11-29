"""UC7-to-UC8 transfer, synthetic batch reconciliation and exporter regressions."""

import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import openpyxl
import pytest
from jsonschema import Draft7Validator

import contracts
import work_program_generator as wpg
from test_answer_text import FakeBatches, batch_result, block, message, use_batch
from test_followups import AUDITORS, make_rcm, model_entry, stub_batch

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "synthetic"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_demo_transfers_a_uc7_schema_fixture_without_network(monkeypatch, tmp_path):
    rcm_path = DEMO / "rcm.json"
    directory_path = DEMO / "resources.json"
    rcm = load_json(rcm_path)
    original_inputs = (rcm_path.read_bytes(), directory_path.read_bytes())
    producer_schema = load_json(ROOT / "Input" / "rcm-schema.json")
    Draft7Validator(producer_schema, format_checker=Draft7Validator.FORMAT_CHECKER).validate(rcm)
    for schema in (contracts.RCM.schema, contracts.RESOURCES.schema, contracts.WORK_PROGRAM.schema):
        Draft7Validator.check_schema(schema)
    monkeypatch.setattr(wpg, "load_dotenv", lambda: pytest.fail("demo must skip dotenv"))
    monkeypatch.setenv("AUDIT_SCOPE_PERIOD", "Jan-Dec 1901")
    output = tmp_path / "work_program.json"
    monkeypatch.setattr(sys, "argv", ["work_program_generator.py", "--demo", "--output", str(output)])
    wpg.main()

    report = load_json(output)
    contracts.WORK_PROGRAM.validate(report)
    assert report["run_status"] == "complete"
    assert report["mode"] == "demo"
    assert report["scope_period"] == "Jan-Dec 2025"
    assert report["review_status"] == "planning_draft"
    assert report["expected_controls"] == 3
    assert report["input_provenance"] == {
        "rcm_sha256": hashlib.sha256(original_inputs[0]).hexdigest(),
        "resources_sha256": hashlib.sha256(original_inputs[1]).hexdigest(),
        "digest_basis": "file_bytes",
    }
    # An independent, test-only consumer resolves each UC8 handoff using the
    # pointer and joins a synthetic finding to its control objective by ID.
    control_by_id = {}
    for entry in report["work_program"]:
        resolved = rcm
        for segment in entry["source"]["rcm_pointer"].split("/")[1:]:
            resolved = resolved[int(segment)] if isinstance(resolved, list) else resolved[segment]
        assert resolved["control_id"] == entry["source"]["request_id"] == entry["control_id"]
        assert resolved["description"] == entry["control"]
        assert resolved["frequency"] == entry["control_frequency"]
        control_by_id[entry["control_id"]] = entry["control_objective"]
    assert len(control_by_id) == 3
    synthetic_finding = {"control_id": "CTRL-0003", "finding_id": "F-SYNTHETIC"}
    assert control_by_id[synthetic_finding["control_id"]].startswith("Access approval")
    assert report["work_program"][2]["source"]["upstream_references"] == ["SYN-WAREHOUSE#2"]
    assert [(row["assigned_hours"], row["status"]) for row in report["resource_alert"]["resource_summary"]] == [
        (4, "OVERRUN"), (2, "OK"), (0, "OK")
    ]
    assert report["resource_alert"]["resource_summary"][0]["delta"] == 1
    assert "SYNTHETIC DEMO" in output.with_suffix(".md").read_text(encoding="utf-8")
    workbook = openpyxl.load_workbook(output.with_suffix(".xlsx"))
    assert workbook.active.title == "Run Status"
    assert workbook.active["B1"].value == "COMPLETE"
    assert workbook["Work Program"]["T2"].value == "/risks/0/stage2/controls/0"
    assert workbook["Work Program"].max_row == 7
    assert workbook["Resource Summary"].max_row == 4
    log = load_json(output.with_name("work_program_log.json"))
    assert report["run_log"] == log
    assert log["api_entrypoint"] is None and log["model"] is None
    assert len(log["requests"]) == len(log["responses"]) == 3
    assert {response["status"] for response in log["responses"]} == {"synthetic"}
    assert (rcm_path.read_bytes(), directory_path.read_bytes()) == original_inputs


@pytest.mark.parametrize(
    ("rcm", "match"),
    [
        ({"controls": [{"control_id": "C-1"}]}, "RCM.*required"),
        ({"rcm_version": "1.0.0", "risks": []}, "RCM/rcm_version"),
        ({"rcm_version": "2.0.0", "risks": []}, "RCM/risks"),
        (make_rcm(), r"RCM/risks/0/stage2/controls"),
        (make_rcm("C-1", "C-1"), "duplicate control ID"),
        (make_rcm("bad id"), "control_id"),
    ],
)
def test_bad_rcm_is_rejected_before_batch(rcm, match):
    with pytest.raises(ValueError, match=match):
        wpg.generate_work_program(rcm, AUDITORS)


def test_repeated_control_in_different_risks_gets_distinct_request_ids():
    data = make_rcm("C-1")
    data["risks"].append(dict(data["risks"][0], risk_id="R-2"))
    contracts.validate_inputs(data, AUDITORS)
    controls = wpg.flatten_rcm(data)
    assert [control["control_id"] for control in controls] == ["C-1", "C-1"]
    assert len({wpg.request_id(control) for control in controls}) == 2


def test_it_assessment_must_refer_to_its_own_control():
    data = make_rcm("C-1")
    data["risks"][0]["stage3"]["controls_it_assessment"] = [{"control_id": "C-2"}]
    with pytest.raises(ValueError, match=r"stage3.*outside this risk"):
        wpg.generate_work_program(data, AUDITORS)


@pytest.mark.parametrize(
    ("auditors", "match"),
    [
        ([], "Resources"),
        ([dict(AUDITORS[0], available_hours=-1)], "available_hours"),
        ([dict(AUDITORS[0], available_hours=True)], "available_hours"),
        ([dict(AUDITORS[0], skills=["  "])], "skills"),
        ([AUDITORS[0], dict(AUDITORS[0], name="  alex auditor ")], "duplicate auditor"),
    ],
)
def test_bad_resources_are_rejected_before_batch(auditors, match):
    with pytest.raises(ValueError, match=match):
        wpg.generate_work_program(make_rcm("C-1"), auditors)


@pytest.mark.parametrize("text", ['{"x": 1, "x": 2}', '{"x": NaN}', '{"x": 1e999}', r'{"x": "\ud800"}'])
def test_ambiguous_json_is_rejected(text):
    with pytest.raises(ValueError):
        contracts.strict_json(text)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda a: a["test_of_design"].update(estimated_hours="5"),
        lambda a: a["test_of_design"].update(skill_required=" "),
        lambda a: a["tests_of_effectiveness"][0].update(sampling_approach=None),
        lambda a: a["tests_of_effectiveness"][0]["sampling_approach"].update(sample_size=None),
        lambda a: a["tests_of_effectiveness"][0].update(observed_exceptions=["A result"]),
        lambda a: a["tests_of_effectiveness"][0].update(conclusion="Passed"),
        lambda a: a.update(overall_conclusion="Effective"),
        lambda a: a.update(control_design_effectiveness="Strong"),
    ],
)
def test_invalid_or_result_bearing_model_answers_are_incomplete(monkeypatch, mutation):
    answer = model_entry("C-1")
    mutation(answer)
    stub_batch(monkeypatch, {"C-1": answer})
    report = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    assert report["run_status"] == "incomplete"
    assert report["failed_controls"] == ["C-1"]
    entry = report["work_program"][0]
    assert entry["source"]["rcm_pointer"] == "/risks/0/stage2/controls/0"
    assert "error" in entry
    assert "test_of_design" not in entry


def successfully_answer(control_id, *, response_id=None, **message_options):
    answer = json.dumps(model_entry(control_id))
    return batch_result(response_id or control_id, message(block("text", answer), **message_options))


def test_valid_out_of_order_responses_preserve_input_order_and_trace(monkeypatch):
    fake = FakeBatches([successfully_answer("C-2"), successfully_answer("C-1")])
    monkeypatch.setattr(wpg, "client", SimpleNamespace(messages=SimpleNamespace(batches=fake)))
    report = wpg.generate_work_program(make_rcm("C-1", "C-2"), AUDITORS)
    assert report["run_status"] == "complete"
    assert [entry["control_id"] for entry in report["work_program"]] == ["C-1", "C-2"]
    log = report["run_log"]
    assert [record["custom_id"] for record in log["responses"]] == ["C-2", "C-1"]
    for request, sent in zip(log["requests"], fake.created, strict=True):
        assert request["custom_id"] == sent["custom_id"]
        assert request["user_prompt"] == sent["params"]["messages"][0]["content"]
        assert log["system_prompt"] == sent["params"]["system"]
    assert log["token_totals"] == {"input_tokens": 20, "output_tokens": 40, "total_tokens": 60}


def test_duplicate_response_cannot_overwrite_an_expected_answer(monkeypatch):
    use_batch(monkeypatch, [successfully_answer("C-1"), successfully_answer("C-1")])
    report = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    assert report["run_status"] == "incomplete"
    assert report["failed_controls"] == ["C-1"]
    assert "Duplicate" in report["batch_issues"][0]
    assert len(report["run_log"]["responses"]) == 2


def test_unexpected_response_marks_every_output_incomplete(monkeypatch, tmp_path):
    use_batch(monkeypatch, [successfully_answer("C-1"), successfully_answer("C-9")])
    rcm, resources = tmp_path / "rcm.json", tmp_path / "resources.json"
    rcm.write_text(json.dumps(make_rcm("C-1")), encoding="utf-8")
    resources.write_text(json.dumps(AUDITORS), encoding="utf-8")
    output = tmp_path / "work_program.json"
    monkeypatch.setattr(sys, "argv", [
        "work_program_generator.py", "--rcm", str(rcm), "--resources", str(resources), "--output", str(output),
    ])
    with pytest.raises(SystemExit, match="Unexpected batch response ID"):
        wpg.main()
    report = load_json(output)
    assert report["run_status"] == "incomplete"
    assert report["failed_controls"] == []
    assert "Unexpected" in report["batch_issues"][0]
    assert "**INCOMPLETE" in output.with_suffix(".md").read_text(encoding="utf-8")
    assert openpyxl.load_workbook(output.with_suffix(".xlsx")).active["B1"].value == "INCOMPLETE"
    assert load_json(tmp_path / "work_program_log.json")["run_status"] == "incomplete"


@pytest.mark.parametrize("result_type", ["canceled", "expired"])
def test_non_success_batch_record_without_error_object_is_logged(monkeypatch, result_type):
    response = SimpleNamespace(custom_id="C-1", result=SimpleNamespace(type=result_type))
    use_batch(monkeypatch, [response])
    report = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    assert report["failed_controls"] == ["C-1"]
    assert result_type in report["work_program"][0]["error"]
    assert report["run_log"]["responses"][0]["status"] == result_type


def test_apparently_valid_json_with_truncated_stop_reason_fails(monkeypatch):
    use_batch(monkeypatch, [successfully_answer("C-1", stop_reason="max_tokens")])
    report = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    assert report["failed_controls"] == ["C-1"]
    assert "stopped early" in report["work_program"][0]["error"]


@pytest.mark.parametrize("failure", [TimeoutError(), httpx.ReadError("stream interrupted"), json.JSONDecodeError("invalid JSONL", "!", 0)])
def test_transport_failure_after_all_expected_rows_is_still_incomplete(monkeypatch, failure):
    class InterruptedResults(FakeBatches):
        def results(self, batch_id):
            yield successfully_answer("C-1")
            raise failure

    batches = InterruptedResults([])
    monkeypatch.setattr(wpg, "client", SimpleNamespace(messages=SimpleNamespace(batches=batches)))
    report = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    assert report["run_status"] == "incomplete"
    assert not report["failed_controls"]
    assert "result retrieval" in report["batch_issues"][0]
    assert report["run_log"]["batch_id"] == "batch_synthetic"
    assert len(batches.created) == 1


def test_no_skill_substring_match_or_retained_model_assignment(monkeypatch):
    answer = model_entry("C-1")
    answer["test_of_design"]["assigned_to"] = "Fabricated auditor"
    stub_batch(monkeypatch, {"C-1": answer})
    report = wpg.generate_work_program(
        make_rcm("C-1"), [{"name": "Synthetic Auditor", "skills": ["data analysis"], "available_hours": 6}]
    )
    entry = report["work_program"][0]
    assert entry["test_of_design"]["assigned_to"] is None
    assert entry["tests_of_effectiveness"][0]["assigned_to"] is None
    assert "unassigned" in report["resource_alert"]["alerts"][0]


def test_assignments_share_remaining_capacity_across_different_skills(monkeypatch):
    answer = model_entry("C-1")
    answer["tests_of_effectiveness"][0]["skill_required"] = "IT"
    stub_batch(monkeypatch, {"C-1": answer})
    auditors = [
        {"name": "A", "skills": ["analysis", "it"], "available_hours": 6},
        {"name": "B", "skills": [" iT "], "available_hours": 5},
    ]
    report = wpg.generate_work_program(make_rcm("C-1"), auditors)
    entry = report["work_program"][0]
    assert entry["test_of_design"]["assigned_to"] == "A"
    assert entry["tests_of_effectiveness"][0]["assigned_to"] == "B"


def test_key_control_still_gets_inquiry_flag_under_medium_risk(monkeypatch):
    rcm = make_rcm("C-1", rating="Medium")
    rcm["risks"][0]["stage2"]["controls"][0]["significance"] = "Key"
    answer = model_entry("C-1", methodology="Inquiry")
    answer["test_of_design"]["evidence"] = " "
    stub_batch(monkeypatch, {"C-1": answer})
    report = wpg.generate_work_program(rcm, AUDITORS)
    entry = report["work_program"][0]
    assert entry["significance"] == "Medium"
    assert {"INQUIRY_ONLY", "EVIDENCE_MISSING"} <= set(entry["sufficiency_flags"])


def test_random_sampling_requires_a_size_but_exception_based_does_not(monkeypatch):
    answer = model_entry("C-1")
    sampling = answer["tests_of_effectiveness"][0]["sampling_approach"]
    sampling.update(method="Exception-based (all logged exceptions)", sample_size=None)
    stub_batch(monkeypatch, {"C-1": answer})
    assert wpg.generate_work_program(make_rcm("C-1"), AUDITORS)["run_status"] == "complete"
    sampling["method"] = "Random"
    assert wpg.generate_work_program(make_rcm("C-1"), AUDITORS)["run_status"] == "incomplete"


def test_output_must_not_overwrite_either_input_via_any_artifact(monkeypatch, tmp_path):
    output = tmp_path / "work_program.json"
    rcm = tmp_path / "rcm.json"
    resource = output.with_name("work_program_log.json")
    rcm.write_text(json.dumps(make_rcm("C-1")), encoding="utf-8")
    resource.write_text(json.dumps(AUDITORS), encoding="utf-8")
    original = resource.read_bytes()
    monkeypatch.setattr(sys, "argv", [
        "work_program_generator.py", "--rcm", str(rcm), "--resources", str(resource), "--output", str(output),
    ])
    with pytest.raises(SystemExit, match="overwrite an input"):
        wpg.main()
    assert resource.read_bytes() == original
    assert not output.exists()


def test_output_rejects_a_hard_link_to_an_input(tmp_path):
    rcm, resources = tmp_path / "rcm.json", tmp_path / "resources.json"
    rcm.touch()
    resources.touch()
    output = tmp_path / "work_program.json"
    os.link(rcm, output)
    with pytest.raises(ValueError, match="overwrite an input"):
        wpg.output_paths(output, (rcm, resources))


def test_demo_does_not_overwrite_an_in_progress_output_directory(monkeypatch, tmp_path):
    (tmp_path / ".uc8-run.lock").mkdir()
    output = tmp_path / "work_program.json"
    monkeypatch.setattr(sys, "argv", ["work_program_generator.py", "--demo", "--output", str(output)])
    with pytest.raises(SystemExit, match="existing run lock"):
        wpg.main()
    assert not output.exists()


def test_render_failure_preserves_previous_artifacts(monkeypatch, tmp_path):
    output = tmp_path / "work_program.json"
    monkeypatch.setattr(sys, "argv", ["work_program_generator.py", "--demo", "--output", str(output)])
    wpg.main()
    published = {path: path.read_bytes() for path in tmp_path.iterdir()}
    original_replace = Path.replace

    def fail_when_publishing_spreadsheet(path, target):
        if path.name == output.with_suffix(".xlsx").name:
            raise OSError("synthetic filesystem failure")
        return original_replace(path, target)

    monkeypatch.setattr(Path, "replace", fail_when_publishing_spreadsheet)
    with pytest.raises(SystemExit, match="synthetic filesystem failure"):
        wpg.main()
    assert {path: path.read_bytes() for path in tmp_path.iterdir()} == published


def test_excel_keeps_error_shaped_strings_as_text(tmp_path):
    output = tmp_path / "sample.xlsx"
    answer = model_entry("C-1")
    answer["test_of_design"]["evidence"] = "#REF!"
    wpg.to_excel([answer], {"resource_summary": []}, output)
    cell = openpyxl.load_workbook(output)["Work Program"]["K2"]
    assert cell.value == "#REF!" and cell.data_type == "s"
