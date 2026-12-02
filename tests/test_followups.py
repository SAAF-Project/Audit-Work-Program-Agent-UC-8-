"""Tests for AUDIT-CRITERIA CO-2.2 (INQUIRY_ONLY for High or Key significance) and N-9 (a failed model request).

All data is synthetic and every model call is replaced by a stub; nothing here uses the network.
Run from the repository root: ``python -m pytest tests``.
"""
import json
import sys

import pytest

import work_program_generator as wpg


# --- synthetic input ---------------------------------------------------------------------------------------------

def make_rcm(*control_ids, rating="High"):
    """A minimal UC7-style RCM: one risk with one control per id."""
    return {
        "rcm_version": "2.0.0",
        "risks": [{
            "risk_id": "R-1",
            "stage1": {"risk_statement": "Synthetic risk", "risk_category": "Financial"},
            "stage2": {
                "inherent_risk_rating": rating,
                "controls": [
                    {"control_id": cid, "description": f"Synthetic control {cid}", "execution_type": "Manual",
                     "control_owner": "Pat Owner", "frequency": "Monthly"}
                    for cid in control_ids
                ],
            },
            "stage3": {},
        }]
    }


AUDITORS = [{"name": "Alex Auditor", "skills": ["analysis"], "available_hours": 100}]


def toe(methodology="Re-performance", **over):
    step = {
        "population": "All invoices in the ERP system for 2025",
        "sampling_approach": {"method": "random", "sample_size": 30, "rationale": "n/a"},
        "step": "Test a sample", "methodology": methodology, "evidence": "Invoice and approval log",
        "pass_criteria": "Approved before payment", "estimated_hours": 4, "skill_required": "analysis",
        "assigned_to": None,
    }
    step.update(over)
    return step


def model_entry(control_id, methodology="Re-performance"):
    """What the model returns for one control, in the shape SYSTEM_PROMPT asks for."""
    return {
        "control_id": control_id, "control": f"Synthetic control {control_id}", "risk_id": "R-1",
        "risk": "Synthetic risk", "significance": "High", "control_objective": "Synthetic objective",
        "control_frequency": "Monthly", "control_owner": "Pat Owner",
        "test_of_design": {"step": "Walk through", "methodology": "Inspection", "evidence": "Procedure",
                           "pass_criteria": "Designed as described", "estimated_hours": 2,
                           "skill_required": "analysis", "assigned_to": None},
        "tests_of_effectiveness": [toe(methodology)],
    }


def stub_batch(monkeypatch, results):
    """Replace the only function that talks to the API. ``results`` maps control_id -> dict | Exception | None."""
    def fake(controls, auditors, **kwargs):
        run_log = wpg.batch_log("provider")
        run_log["batch_id"] = "batch_synthetic_stub"
        run_log["requests"] = [
            {"custom_id": wpg.request_id(control), "user_prompt": wpg.build_user_prompt(control, auditors)}
            for control in controls
        ]
        run_log["responses"] = [
            {"custom_id": request, "status": "succeeded", "raw_response": json.dumps(result),
             "input_tokens": 0, "output_tokens": 0}
            for request, result in results.items() if isinstance(result, dict)
        ]
        return results, run_log

    monkeypatch.setattr(wpg, "call_claude_batch", fake)


# --- CO-2.2: INQUIRY_ONLY for High or Key significance ------------------------------------------------------------

@pytest.mark.parametrize("significance", ["High", "Key", "high", "KEY", " Key "])
def test_inquiry_only_is_flagged_for_high_or_key(significance):
    entry = {"tests_of_effectiveness": [toe("Inquiry"), toe("inquiry")]}
    assert "INQUIRY_ONLY" in wpg.sufficiency_check(entry, significance)["sufficiency_flags"]


@pytest.mark.parametrize("significance", ["Medium", "Low", "", None, "Highly unusual"])
def test_inquiry_only_is_not_flagged_for_other_significance(significance):
    entry = {"tests_of_effectiveness": [toe("Inquiry")]}
    assert "INQUIRY_ONLY" not in wpg.sufficiency_check(entry, significance)["sufficiency_flags"]


def test_inquiry_only_is_not_flagged_when_one_step_uses_another_method():
    entry = {"tests_of_effectiveness": [toe("Inquiry"), toe("Re-performance")]}
    assert "INQUIRY_ONLY" not in wpg.sufficiency_check(entry, "Key")["sufficiency_flags"]


def test_inquiry_only_is_not_flagged_without_tests_of_effectiveness():
    assert "INQUIRY_ONLY" not in wpg.sufficiency_check({"tests_of_effectiveness": []}, "High")["sufficiency_flags"]


# --- N-9: a failed model request ----------------------------------------------------------------------------------

def run_with_failures(monkeypatch):
    """C-1 succeeds, C-2 failed at the batch, C-3 returned unparseable JSON, C-4 returned nothing, C-5 a list."""
    stub_batch(monkeypatch, {
        "C-1": model_entry("C-1"),
        "C-2": Exception("Batch error: overloaded"),
        "C-3": json.JSONDecodeError("Expecting value", "not json", 0),
        "C-4": None,
        "C-5": ["not", "an", "object"],
    })
    return wpg.generate_work_program(make_rcm("C-1", "C-2", "C-3", "C-4", "C-5"), AUDITORS)


def test_failed_requests_make_the_run_incomplete(monkeypatch):
    result = run_with_failures(monkeypatch)
    assert result["run_status"] == "incomplete"
    assert result["failed_controls"] == ["C-2", "C-3", "C-4", "C-5"]
    by_id = {e["control_id"]: e for e in result["work_program"]}
    assert "error" not in by_id["C-1"]
    assert all("error" in by_id[c] and by_id[c]["error"] for c in ("C-2", "C-3", "C-4", "C-5"))
    assert "no result" in by_id["C-4"]["error"]


def test_all_requests_succeeding_is_complete(monkeypatch):
    stub_batch(monkeypatch, {"C-1": model_entry("C-1"), "C-2": model_entry("C-2")})
    result = wpg.generate_work_program(make_rcm("C-1", "C-2"), AUDITORS)
    assert result["run_status"] == "complete"
    assert result["failed_controls"] == []


def test_markdown_does_not_raise_and_says_the_run_is_incomplete(monkeypatch):
    result = run_with_failures(monkeypatch)
    md = wpg.to_markdown(result["work_program"], result["resource_alert"])
    assert "**INCOMPLETE" in md.splitlines()[3]  # right under the title, before any control
    assert "4 of 5 controls" in md
    assert "NO WORK PROGRAM GENERATED" in md
    assert "C-1" in md and "Batch error: overloaded" in md


def test_markdown_of_a_complete_run_has_no_incomplete_banner(monkeypatch):
    stub_batch(monkeypatch, {"C-1": model_entry("C-1")})
    result = wpg.generate_work_program(make_rcm("C-1"), AUDITORS)
    md = wpg.to_markdown(result["work_program"], result["resource_alert"])
    assert "**INCOMPLETE" not in md and "NO WORK PROGRAM GENERATED" not in md


def test_markdown_survives_a_model_answer_with_missing_fields():
    partial = {"control_id": "C-1", "test_of_design": {}, "tests_of_effectiveness": []}
    md = wpg.to_markdown([partial], {"resource_summary": [], "alerts": []})
    assert "C-1" in md


def run_main(monkeypatch, tmp_path, results, controls):
    stub_batch(monkeypatch, results)
    rcm, resources = tmp_path / "rcm.json", tmp_path / "resources.json"
    rcm.write_text(json.dumps(make_rcm(*controls)), encoding="utf-8")
    resources.write_text(json.dumps(AUDITORS), encoding="utf-8")
    out = tmp_path / "out" / "work_program.json"
    monkeypatch.setattr(sys, "argv", ["work_program_generator.py", "--rcm", str(rcm),
                                      "--resources", str(resources), "--output", str(out)])
    return out


def test_main_exits_non_zero_but_writes_every_file_when_a_request_failed(monkeypatch, tmp_path):
    out = run_main(monkeypatch, tmp_path, {"C-1": model_entry("C-1"), "C-2": Exception("Batch error: boom")},
                   ["C-1", "C-2"])
    with pytest.raises(SystemExit) as stopped:
        wpg.main()
    assert stopped.value.code not in (0, None)
    assert "C-2" in str(stopped.value.code)
    for path in (out, out.with_suffix(".md"), out.with_suffix(".xlsx"), out.with_name("work_program_log.json")):
        assert path.exists(), f"{path.name} was not written"
    written = json.loads(out.read_text(encoding="utf-8"))
    assert written["run_status"] == "incomplete" and written["failed_controls"] == ["C-2"]
    assert "**INCOMPLETE" in out.with_suffix(".md").read_text(encoding="utf-8")


def test_main_exits_zero_when_every_request_succeeded(monkeypatch, tmp_path):
    out = run_main(monkeypatch, tmp_path, {"C-1": model_entry("C-1")}, ["C-1"])
    wpg.main()  # a SystemExit here would fail the test
    assert json.loads(out.read_text(encoding="utf-8"))["run_status"] == "complete"


# --- CO-2.4 / CO-2.7: tests of every item have no sample size ------------------------------------------------------

@pytest.mark.parametrize("method", ["full population", "Full population (CAAT)", "exception-based"])
@pytest.mark.parametrize("rationale", ["Test 100% of the logged exceptions", ""])
def test_a_test_of_every_item_without_a_sample_size_does_not_raise_sample_too_small(method, rationale):
    step = toe(sampling_approach={"method": method, "sample_size": None, "rationale": rationale})
    flags = wpg.sufficiency_check({"tests_of_effectiveness": [step]}, "Medium")["sufficiency_flags"]
    assert "SAMPLE_TOO_SMALL" not in flags


@pytest.mark.parametrize(
    ("rationale", "flagged"),
    [("", True), (" \t\n", True), (" Reconciled population and approved scope. ", False)],
)
def test_small_sample_requires_a_nonblank_rationale(rationale, flagged):
    step = toe(sampling_approach={"method": "random", "sample_size": 10, "rationale": rationale})
    flags = wpg.sufficiency_check({"tests_of_effectiveness": [step]}, "Medium")["sufficiency_flags"]
    assert ("SAMPLE_TOO_SMALL" in flags) is flagged
