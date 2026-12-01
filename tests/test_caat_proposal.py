"""Exercise the CAAT proposal boundary with authored data and mock HTTP."""

from copy import deepcopy
import json

import openpyxl
import pytest

from publication import Publication, artifact_paths
import work_program_generator as wpg
from test_contracts import DEMO, load_json
from test_native_batch import NativeBatch, provider_row

FIXTURE = DEMO / "caat"


def authored_batch(tmp_path, monkeypatch):
    monkeypatch.setattr(wpg, "load_dotenv", lambda: None)
    monkeypatch.setenv("AUDIT_SCOPE_PERIOD", "Jan-Dec 2025")
    run = NativeBatch(tmp_path, monkeypatch)
    run.rcm = FIXTURE / "rcm.json"
    run.resources = FIXTURE / "resources.json"
    return run


def authored_rows(answers):
    def answer_into(reply, answer):
        reply.clear()
        reply.update(deepcopy(answer))

    return [provider_row(key, mutate=lambda reply, answer=answer: answer_into(reply, answer))
            for key, answer in answers.items()]


def test_native_caat_proposal_is_grounded_and_labelled_for_review(tmp_path, monkeypatch):
    run = authored_batch(tmp_path, monkeypatch)
    answers = load_json(FIXTURE / "responses.json")
    run.run(authored_rows(answers), xlsx_layout="review")
    report = run.report("complete")
    automated, manual = report["work_program"]
    proposal = automated["tests_of_effectiveness"][0]
    noncandidate = manual["tests_of_effectiveness"][0]
    assert automated["source"]["upstream_references"] == ["SYN-AP-REGISTER"]
    assert "Fictional ERP AP payment register" in run.sent[0]["params"]["messages"][0]["content"]
    assert "Jan-Dec 2025" in run.sent[0]["params"]["messages"][0]["content"]
    prompt = run.sent[0]["params"]["system"]
    assert prompt == report["run_log"]["system_prompt"]
    assert "plausible source for the full scoped" in prompt
    assert "Never invent tables, physical columns or access" in prompt
    assert "both CAAT fields to null" in prompt
    assert "Do not execute code or claim results" in prompt
    assert proposal["population"] == answers["C-CAAT"]["tests_of_effectiveness"][0]["population"]
    assert proposal["sampling_approach"] == {
        "method": "full population", "sample_size": None,
        "rationale": "Test every posted payment in the Fictional ERP AP payment register for Jan-Dec 2025.",
    }
    assert proposal["caat_tool"] == "Python/pandas on the proposed AP payment-register CSV"
    assert "Confirm read access, complete coverage and field mappings" in proposal["caat_pseudocode"]
    assert "multiple distinct payment references for review" in proposal["caat_pseudocode"]
    assert "independent settlement evidence before confirming a duplicate" in proposal["caat_pseudocode"]
    assert "Jan-Dec 2025" in proposal["evidence"]
    assert proposal["conclusion"] is None and proposal["observed_exceptions"] == []
    assert noncandidate["caat_tool"] is noncandidate["caat_pseudocode"] is None
    assert manual["model_notes"] == answers["C-MANUAL"]["sufficiency_flags"]
    assert report["review_status"] == "planning_draft"
    assert {row["custom_id"]: json.loads(row["raw_response"]) for row in report["run_log"]["responses"]} == answers
    assert run.receipt("C-CAAT").is_file() and run.receipt("C-MANUAL").is_file()

    markdown = run.output.with_suffix(".md").read_text(encoding="utf-8")
    assert "**Proposed CAAT tool:**" in markdown and "**Proposed CAAT approach:**" in markdown
    assert "CAAT suitability:** Open for auditor and data-specialist review" in markdown
    workbook = openpyxl.load_workbook(run.output.with_suffix(".xlsx"))
    try:
        summary = dict(workbook["Summary"].values)
        assert summary["Steps with a proposed CAAT"] == 1
        assert summary["CAAT suitability"].startswith("Open for auditor and data-specialist review")
        worksheet = workbook["Work Program"]
        rows = list(worksheet.values)
        assert worksheet.cell(1, rows[0].index("CAAT Tool") + 1).comment.text.startswith("Proposed CAAT tool")
        analytical = dict(zip(rows[0], rows[2]))
        inspection = dict(zip(rows[0], rows[4]))
        assert analytical["CAAT Tool"] == proposal["caat_tool"]
        assert analytical["Proposed CAAT Approach"] == proposal["caat_pseudocode"]
        assert inspection["CAAT Tool"] is inspection["Proposed CAAT Approach"] is None
    finally:
        workbook.close()


def test_native_half_proposal_stays_unprocessed_with_raw_trace_and_review_error(tmp_path, monkeypatch):
    run = authored_batch(tmp_path, monkeypatch)
    answers = load_json(FIXTURE / "responses.json")
    del answers["C-CAAT"]["tests_of_effectiveness"][0]["caat_pseudocode"]
    with pytest.raises(SystemExit, match="incomplete run. Failed requests: C-CAAT"):
        run.run(authored_rows(answers), xlsx_layout="review")
    report = run.report("incomplete")
    refused, manual = report["work_program"]
    error = refused["error"]
    assert "/tests_of_effectiveness/0" in error
    assert "requires both caat_tool and caat_pseudocode as nonblank text" in error
    assert report["failed_request_ids"] == ["C-CAAT"]
    assert "tests_of_effectiveness" not in refused and "error" not in manual
    assert run.state["status"] == "incomplete"
    assert not run.receipt("C-CAAT").exists() and run.receipt("C-MANUAL").is_file()
    assert json.loads(report["run_log"]["responses"][0]["raw_response"]) == answers["C-CAAT"]
    assert error in run.output.with_suffix(".md").read_text(encoding="utf-8")
    with run.output.with_suffix(".xlsx").open("rb") as handle:
        workbook = openpyxl.load_workbook(handle, read_only=True)
        try:
            assert dict(workbook["Summary"].values)["Steps with a proposed CAAT"] == 0
            assert any(row[1] == "Unprocessed control" and row[7] == error
                       for row in workbook["Quality Alerts"].values)
        finally:
            workbook.close()


@pytest.mark.parametrize("tool, approach", [(None, "Group records"), ("Python", None), ("Python", " \t"), ("", " ")])
def test_generation_rejects_half_and_blank_text(tool, approach):
    control = wpg.flatten_rcm(load_json(FIXTURE / "rcm.json"))[0]
    answer = load_json(FIXTURE / "responses.json")["C-CAAT"]
    answer["tests_of_effectiveness"][0].update(caat_tool=tool, caat_pseudocode=approach)
    with pytest.raises(ValueError, match="a CAAT proposal requires both"):
        wpg.validated_entry(answer, control)


def test_historical_half_proposal_publication_can_still_be_verified(tmp_path, monkeypatch):
    run = authored_batch(tmp_path, monkeypatch)
    answers = load_json(FIXTURE / "responses.json")
    run.run(authored_rows(answers))
    report = run.report("complete")
    report["work_program"][0]["tests_of_effectiveness"][0]["caat_tool"] = None
    answers["C-CAAT"]["tests_of_effectiveness"][0]["caat_tool"] = None
    report["run_log"]["responses"][0]["raw_response"] = json.dumps(answers["C-CAAT"])
    paths = artifact_paths(tmp_path / "historical.json")
    wpg.write_outputs(report, paths)
    verified = Publication(paths).verified_snapshot()
    assert verified.report["work_program"][0]["tests_of_effectiveness"][0]["caat_tool"] is None
    assert verified.report["run_status"] == "complete"


def test_native_resume_with_changed_prompt_keeps_existing_checkpoint(tmp_path, monkeypatch):
    run = authored_batch(tmp_path, monkeypatch)
    rows = authored_rows(load_json(FIXTURE / "responses.json"))
    with monkeypatch.context() as earlier:
        earlier.setattr(wpg, "SYSTEM_PROMPT", "Synthetic earlier request contract")
        with pytest.raises(SystemExit, match="Failed requests: C-MANUAL"):
            run.run(rows[:1])
    previous_batch = run.state["batch_id"]
    calls = run.calls[:]
    with pytest.raises(SystemExit, match="Inputs, scope or request contract differ"):
        run.run(rows, resume=True)
    assert run.state["batch_id"] == previous_batch
    assert run.calls == calls
