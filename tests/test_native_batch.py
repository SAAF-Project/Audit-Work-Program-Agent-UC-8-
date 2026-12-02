"""Replay provider protocol failures through the real pinned SDK and HTTP transport."""

from copy import deepcopy
import json
import socket
import sys
from pathlib import Path

from anthropic import Anthropic
import httpx
import openpyxl
import pytest
from jsonschema import Draft7Validator

import contracts
import work_program_generator as wpg
from test_contracts import DEMO, ROOT, load_json
from test_followups import AUDITORS, make_rcm, model_entry

BATCH_ID = "msgbatch_synthetic"
BASE_URL = "https://uc8-fixture.invalid"


def provider_row(control_id, *, custom_id=None, risk_id=None, mutate=None):
    answer = model_entry(control_id)
    if risk_id is not None:
        answer.update(risk_id=risk_id, control_objective=f"Objective planned for {risk_id}")
    if mutate is not None:
        mutate(answer)
    return {
        "custom_id": custom_id or control_id,
        "result": {
            "type": "succeeded",
            "message": {
                "id": "msg_synthetic", "type": "message", "role": "assistant", "model": "synthetic",
                "content": [{"type": "text", "text": json.dumps(answer)}],
                "stop_reason": "end_turn", "usage": {"input_tokens": 6, "output_tokens": 4},
            },
        },
    }


class NativeBatch:
    def __init__(self, tmp_path, monkeypatch, rcm=None, auditors=None):
        self.rcm = tmp_path / "rcm.json"
        self.resources = tmp_path / "resources.json"
        self.output = tmp_path / "report.json"
        self.checkpoint = tmp_path / ".report.uc8-batch"
        self.rcm.write_text(json.dumps(rcm if rcm is not None else make_rcm("C-1", "C-2")), encoding="utf-8")
        self.resources.write_text(json.dumps(auditors if auditors is not None else AUDITORS), encoding="utf-8")
        self.monkeypatch = monkeypatch
        self.calls = []
        self.sent = []
        self.observed_states = []

        def forbid_network(*args, **kwargs):
            pytest.fail("A native batch test attempted a real socket connection")

        monkeypatch.setattr(socket.socket, "connect", forbid_network)
        monkeypatch.setattr(socket.socket, "connect_ex", forbid_network)

    def run(
        self, rows=(), *, results_url=True, lose_submission=False, error_status=None, resume=False,
        created=None, retrieved=None, redirect=None, xlsx_layout=None, rcm_context=None, assignment_policy=None,
        population_evidence=None,
    ):
        results_path = f"/v1/messages/batches/{BATCH_ID}/results"
        batch = {
            "id": BATCH_ID, "type": "message_batch", "processing_status": "ended",
            "results_url": f"{BASE_URL}{results_path}" if results_url else None,
        }

        def answer(request):
            self.calls.append((request.method, request.url.path))
            state = load_json(self.checkpoint / "state.json")
            self.observed_states.append(state)
            if request.method == "POST":
                assert state["status"] == "submission_pending"
                assert state["batch_id"] is None
                self.sent = json.loads(request.content)["requests"]
                if lose_submission:
                    raise httpx.ReadError("mock response lost after submission", request=request)
                return httpx.Response(200, json=batch | (created or {}))
            else:
                assert state["batch_id"] == BATCH_ID, "the ID must be durable before the first GET"
            if request.url.path == results_path:
                if redirect is not None:
                    return httpx.Response(302, headers={"location": redirect})
                if error_status is not None:
                    return httpx.Response(error_status, json={
                        "type": "error", "error": {"type": "internal_server_error", "message": "synthetic"},
                    })
                body = b"".join(row if isinstance(row, bytes) else (json.dumps(row) + "\n").encode() for row in rows)
                return httpx.Response(200, content=body, headers={"content-type": "application/binary"})
            assert request.url.path == f"/v1/messages/batches/{BATCH_ID}", f"unexpected fetch: {request.url}"
            return httpx.Response(200, json=batch | (retrieved or {}))

        with httpx.Client(transport=httpx.MockTransport(answer), trust_env=False) as transport:
            native = Anthropic(api_key="fixture-key-not-for-a-provider", max_retries=0, base_url=BASE_URL, http_client=transport)
            self.monkeypatch.setattr(wpg, "client", native)
            arguments = [
                "uc8", "--rcm", str(self.rcm), "--resources", str(self.resources), "--output", str(self.output),
            ]
            if xlsx_layout:
                arguments.extend(("--xlsx-layout", xlsx_layout))
            if rcm_context is not None:
                arguments.extend(("--rcm-context", str(rcm_context)))
            if assignment_policy is not None:
                arguments.extend(("--assignment-policy", str(assignment_policy)))
            if population_evidence is not None:
                arguments.extend(("--population-evidence", str(population_evidence)))
            self.monkeypatch.setattr(sys, "argv", arguments + (["--resume"] if resume else []))
            wpg.main()

    def receipt(self, request_id):
        return wpg.BatchCheckpoint(self.checkpoint, resume=True).receipt_path(request_id)

    @property
    def state(self):
        return load_json(self.checkpoint / "state.json")

    def report(self, status):
        report = load_json(self.output)
        assert report["run_status"] == status
        contracts.validate_work_program(report)
        assert load_json(self.output.with_name("report_log.json")) == report["run_log"]
        assert status.upper() in self.output.with_suffix(".md").read_text(encoding="utf-8")
        book = openpyxl.load_workbook(self.output.with_suffix(".xlsx"))
        assert book.active["B1"].value == status.upper()
        return report


def test_native_finished_batch_without_results_url_has_four_incomplete_artifacts(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="finished batch has no results URL"):
        run.run(results_url=False)
    report = run.report("incomplete")
    assert report["run_log"]["batch_id"] == run.state["batch_id"] == BATCH_ID
    assert report["failed_request_ids"] == ["C-1", "C-2"]
    assert run.calls == [("POST", "/v1/messages/batches")]


def test_native_success_row_without_message_keeps_other_rows(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch, make_rcm("C-1", "C-2", "C-3"))
    malformed = {"custom_id": "C-2", "result": {"type": "succeeded"}}
    with pytest.raises(SystemExit, match="Failed requests: C-2"):
        run.run([provider_row("C-1"), malformed, provider_row("C-3")])
    report = run.report("incomplete")
    assert [row["control_id"] for row in report["work_program"] if "error" not in row] == ["C-1", "C-3"]
    assert "message content" in report["work_program"][1]["error"]
    assert report["run_log"]["responses"][1]["status"] == "malformed"
    assert run.receipt("C-1").is_file()
    assert run.receipt("C-3").is_file()
    assert not run.receipt("C-2").exists()


@pytest.mark.parametrize(("bad", "message"), [(b"\xff\n", "UnicodeDecodeError"), (b"no-json\n", "JSONDecodeError")])
def test_native_decode_failure_keeps_the_earlier_verified_row(tmp_path, monkeypatch, bad, message):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match=message):
        run.run([provider_row("C-1"), bad, provider_row("C-2")])
    report = run.report("incomplete")
    assert report["failed_request_ids"] == ["C-2"]
    assert report["run_log"]["batch_id"] == run.state["batch_id"] == BATCH_ID
    assert "test_of_design" in report["work_program"][0]
    assert run.receipt("C-1").is_file()
    assert sum(method == "POST" for method, _ in run.calls) == 1


def test_native_results_http_failure_retains_known_id_and_does_not_retry(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="InternalServerError"):
        run.run(error_status=500)
    assert run.report("incomplete")["run_log"]["batch_id"] == BATCH_ID
    assert [method for method, _ in run.calls] == ["POST", "GET"]


def test_native_unknown_post_outcome_is_never_retried(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="APIConnectionError"):
        run.run(lose_submission=True)
    assert run.report("incomplete")["run_log"]["batch_id"] is None
    assert run.state["status"] == "submission_unknown"
    assert run.state["batch_id"] is None
    with pytest.raises(SystemExit, match="prior submission checkpoint exists"):
        run.run()
    with pytest.raises(SystemExit, match="Submission outcome is unknown"):
        run.run(resume=True)
    assert run.calls == [("POST", "/v1/messages/batches")]
    assert "fixture-key" not in (run.checkpoint / "state.json").read_text()


def test_native_resume_replays_verified_rows_without_another_post(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="UnicodeDecodeError"):
        run.run([provider_row("C-1"), b"\xff\n"])
    run.report("incomplete")
    old_receipt = run.receipt("C-1").read_bytes()

    with pytest.raises(SystemExit, match="Used verified checkpoint response"):
        run.run([provider_row("C-2")], resume=True)
    interim = run.report("incomplete")
    assert interim["failed_request_ids"] == []
    assert "test_of_design" in interim["work_program"][0]
    assert interim["run_log"]["responses"][-1]["retained_from_checkpoint"] is True

    run.run([provider_row("C-2"), provider_row("C-1")], resume=True)
    assert run.report("complete")["run_log"]["batch_id"] == BATCH_ID
    assert [attempt["status"] for attempt in run.state["attempts"]] == ["incomplete", "incomplete", "complete"]
    assert run.receipt("C-1").read_bytes() == old_receipt
    with pytest.raises(SystemExit, match="already has a complete report"):
        run.run(resume=True)
    assert sum(method == "POST" for method, _ in run.calls) == 1
    assert not any("fixture-key" in item.read_text() for item in run.checkpoint.iterdir())


def test_native_resume_refuses_input_model_and_scope_changes_without_http(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="finished batch has no results URL"):
        run.run(results_url=False)
    original_calls = list(run.calls)
    original_rcm = run.rcm.read_text()
    run.rcm.write_text(original_rcm + "\n")
    with pytest.raises(SystemExit, match="differ from the checkpoint"):
        run.run(resume=True)
    run.rcm.write_text(original_rcm)
    with monkeypatch.context() as altered:
        altered.setattr(wpg, "MODEL", "mock-other-model")
        with pytest.raises(SystemExit, match="differ from the checkpoint"):
            run.run(resume=True)
    monkeypatch.setenv("AUDIT_SCOPE_PERIOD", "Jan-Dec 2027")
    with pytest.raises(SystemExit, match="differ from the checkpoint"):
        run.run(resume=True)
    assert run.calls == original_calls


def test_native_checkpoint_survives_output_failure_and_resumes(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    rows = [provider_row("C-1"), provider_row("C-2")]

    def fail_write(*args, **kwargs):
        raise OSError("mock exporter failure")

    with monkeypatch.context() as broken:
        broken.setattr(wpg, "write_outputs", fail_write)
        with pytest.raises(SystemExit, match="mock exporter failure"):
            run.run(rows)
    assert not run.output.exists()
    assert run.state["batch_id"] == BATCH_ID and run.state["status"] == "submitted"
    assert len(list(run.checkpoint.glob("*.jsonl-row"))) == 2
    run.run(rows, resume=True)
    assert run.report("complete")["expected_controls"] == 2
    assert sum(method == "POST" for method, _ in run.calls) == 1


def test_checkpoint_path_overlapping_input_never_posts(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    run.checkpoint.mkdir()
    target = run.checkpoint / run.rcm.name
    run.rcm.rename(target)
    run.rcm = target
    original = target.read_bytes()
    with pytest.raises(SystemExit, match="checkpoint would overlap an input"):
        run.run()
    assert target.read_bytes() == original
    assert not run.calls and not run.output.exists()


def producer_shaped_overlap():
    rcm = load_json(DEMO / "rcm.json")
    rcm["risks"][1]["stage2"]["controls"].append(deepcopy(rcm["risks"][0]["stage2"]["controls"][0]))
    producer = Draft7Validator(load_json(ROOT / "Input" / "rcm-schema.json"))
    producer.validate(rcm)
    return rcm


def test_native_producer_schema_accepts_shared_control_identity_without_cross_pairing(tmp_path, monkeypatch):
    rcm = producer_shaped_overlap()
    run = NativeBatch(tmp_path, monkeypatch, rcm)
    controls = wpg.flatten_rcm(rcm)
    rows = [provider_row(entry["control_id"], custom_id=wpg.request_id(entry), risk_id=entry["risk_id"])
            for entry in reversed(controls)]
    run.run(rows)
    report = run.report("complete")
    shared = [row for row in report["work_program"] if row["control_id"] == "CTRL-0001"]
    assert [row["risk_id"] for row in shared] == ["RISK-0001", "RISK-0002"]
    assert [row["control_objective"] for row in shared] == ["Objective planned for RISK-0001", "Objective planned for RISK-0002"]
    assert [row["source"]["rcm_pointer"] for row in shared] == ["/risks/0/stage2/controls/0", "/risks/1/stage2/controls/1"]
    assert len({row["source"]["request_id"] for row in shared}) == 2
    assert len({request["custom_id"] for request in run.sent}) == 4
    assert all(len(request["custom_id"]) <= 64 for request in run.sent)


def test_native_wrong_risk_on_shared_control_is_incomplete_for_that_occurrence(tmp_path, monkeypatch):
    rcm = producer_shaped_overlap()
    run = NativeBatch(tmp_path, monkeypatch, rcm)
    controls = wpg.flatten_rcm(rcm)
    rows = [provider_row(entry["control_id"], custom_id=wpg.request_id(entry), risk_id=entry["risk_id"]) for entry in controls]
    failed = controls[-1]
    rows[-1] = provider_row(failed["control_id"], custom_id=wpg.request_id(failed), risk_id="RISK-0001")
    with pytest.raises(SystemExit, match=wpg.request_id(failed)):
        run.run(rows)
    report = run.report("incomplete")
    assert report["failed_controls"] == ["CTRL-0001"]
    assert report["failed_request_ids"] == [wpg.request_id(failed)]
    assert report["work_program"][-1]["source"] == failed["source"]
    assert "repeated control" in report["work_program"][-1]["error"]


def test_native_wrong_risk_on_unique_control_holds_only_that_control(tmp_path, monkeypatch):
    rcm = make_rcm("C-1", "C-2", "C-3")
    other_risk = make_rcm("C-4")["risks"][0]
    other_risk["risk_id"] = "R-2"
    rcm["risks"].append(other_risk)
    run = NativeBatch(tmp_path, monkeypatch, rcm)
    rows = [
        provider_row("C-1", risk_id="R-2"),
        provider_row("C-2", mutate=lambda answer: answer.pop("risk_id")),
        provider_row("C-3", mutate=lambda answer: answer.update(risk_id=None)),
        provider_row("C-4", risk_id="R-2"),
    ]
    with pytest.raises(SystemExit, match="Failed requests: C-1"):
        run.run(rows)

    report = run.report("incomplete")
    assert report["failed_controls"] == report["failed_request_ids"] == ["C-1"]
    failed, *accepted = report["work_program"]
    assert failed == {
        "control_id": "C-1", "risk_id": "R-1", "source": wpg.flatten_rcm(rcm)[0]["source"],
        "error": "the model answered for risk 'R-2', but 'R-1' was requested",
    }
    assert [(row["control_id"], row["risk_id"]) for row in accepted if "error" not in row] == [
        ("C-2", "R-1"), ("C-3", "R-1"), ("C-4", "R-2"),
    ]


def test_native_omitted_known_objective_is_incomplete(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch, make_rcm("C-1"))
    with pytest.raises(SystemExit, match="Failed requests: C-1"):
        run.run([provider_row("C-1", mutate=lambda answer: answer.pop("control_objective"))])
    report = run.report("incomplete")
    assert "omitted its objective" in report["work_program"][0]["error"]


def test_native_unknown_control_context_can_keep_objective_null(tmp_path, monkeypatch):
    rcm = make_rcm("C-1")
    del rcm["risks"][0]["stage2"]["controls"][0]["description"]
    run = NativeBatch(tmp_path, monkeypatch, rcm)
    run.run([provider_row("C-1", mutate=lambda answer: answer.pop("control_objective"))])
    assert run.report("complete")["work_program"][0]["control_objective"] is None


def test_native_exact_decimal_capacity_and_real_fractional_overrun(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch, make_rcm("C-1"), [
        {"name": "A", "skills": ["analysis"], "available_hours": 0.3},
    ])

    def fractional(answer):
        answer["test_of_design"]["estimated_hours"] = 0.1
        answer["tests_of_effectiveness"][0]["estimated_hours"] = 0.2

    run.run([provider_row("C-1", mutate=fractional)])
    resources = run.report("complete")["resource_alert"]
    assert resources["resource_summary"] == [
        {"auditor": "A", "assigned_hours": 0.3, "available_hours": 0.3, "status": "OK", "delta": 0.0},
    ]
    assert resources["alerts"] == []
    row = run.report("complete")["work_program"][0]
    row["tests_of_effectiveness"][0]["estimated_hours"] = 0.21
    overrun = wpg.check_resource_totals([row], load_json(run.resources))
    assert overrun["resource_summary"][0]["delta"] == 0.01
    assert overrun["resource_summary"][0]["status"] == "OVERRUN"


@pytest.mark.parametrize("mutation", [
    lambda report: report.__setitem__("expected_controls", report["expected_controls"] + 1),
    lambda report: report["work_program"].pop(),
    lambda report: report["run_log"]["requests"].pop(),
    lambda report: report["run_log"]["responses"].clear(),
    lambda report: report["run_log"].__setitem__("batch_id", None),
    lambda report: report["run_log"]["token_totals"].__setitem__("total_tokens", 1),
    lambda report: report["run_log"].__setitem__("scope_period", "Jan-Dec 1993"),
])
def test_external_semantic_validator_rejects_complete_subset_or_trace_drift(tmp_path, monkeypatch, mutation):
    run = NativeBatch(tmp_path, monkeypatch)
    run.run([provider_row("C-1"), provider_row("C-2")])
    report = run.report("complete")
    mutation(report)
    contracts.WORK_PROGRAM.validate(report)  # Shape alone does not correlate fields.
    with pytest.raises(ValueError, match="Work program"):
        contracts.validate_work_program(report)


def test_native_missing_envelope_id_does_not_discard_surrounding_rows(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="missing or invalid response ID"):
        run.run([provider_row("C-1"), b"null\n", provider_row("C-2")])
    report = run.report("incomplete")
    assert report["failed_request_ids"] == []
    assert len(report["run_log"]["responses"]) == 2


def test_native_duplicate_response_is_not_replayed_as_verified(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="Duplicate"):
        run.run([provider_row("C-1"), provider_row("C-1"), provider_row("C-2")])
    assert run.report("incomplete")["failed_request_ids"] == ["C-1"]
    assert len(list(run.checkpoint.glob("hold-*.json"))) == 1

    with pytest.raises(SystemExit, match="Failed requests: C-1"):
        run.run([provider_row("C-2")], resume=True)
    assert "no result returned" in run.report("incomplete")["work_program"][0]["error"]
    assert sum(method == "POST" for method, _ in run.calls) == 1


def test_native_finished_metadata_is_not_refreshed_behind_the_identity_check(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    foreign = {"id": "msgbatch_OTHER", "results_url": f"{BASE_URL}/v1/messages/batches/msgbatch_OTHER/results"}
    run.run([provider_row("C-1"), provider_row("C-2")], retrieved=foreign)
    assert run.report("complete")["run_log"]["batch_id"] == BATCH_ID
    assert run.calls == [
        ("POST", "/v1/messages/batches"),
        ("GET", f"/v1/messages/batches/{BATCH_ID}/results"),
    ]


def test_native_resume_refuses_foreign_batch_metadata_before_result_fetch(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="Failed requests: C-2"):
        run.run([provider_row("C-1")])
    original = run.receipt("C-1").read_bytes()
    n = len(run.calls)
    foreign = {"id": "msgbatch_OTHER", "results_url": f"{BASE_URL}/v1/messages/batches/msgbatch_OTHER/results"}
    with pytest.raises(SystemExit, match="batch ID changed"):
        run.run(resume=True, retrieved=foreign)
    assert run.calls[n:] == [("GET", f"/v1/messages/batches/{BATCH_ID}")]
    report = run.report("incomplete")
    assert report["failed_request_ids"] == ["C-2"]
    assert report["run_log"]["batch_id"] == BATCH_ID
    assert run.receipt("C-1").read_bytes() == original


@pytest.mark.parametrize("url", [
    f"{BASE_URL}/v1/messages/batches/msgbatch_OTHER/results",
    f"https://foreign-fixture.invalid/v1/messages/batches/{BATCH_ID}/results",
    f"{BASE_URL}/v1/messages/batches/{BATCH_ID}/results?other=1",
    f"http://uc8-fixture.invalid/v1/messages/batches/{BATCH_ID}/results",
])
def test_native_refuses_unbound_results_urls_without_fetching(tmp_path, monkeypatch, url):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="results URL does not identify the known batch"):
        run.run(created={"results_url": url})
    assert run.calls == [("POST", "/v1/messages/batches")]
    assert run.report("incomplete")["run_log"]["batch_id"] == BATCH_ID


def test_native_result_redirect_does_not_fetch_the_redirect_target(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="result retrieval failed"):
        run.run(redirect="https://foreign-fixture.invalid/results")
    assert run.calls == [
        ("POST", "/v1/messages/batches"),
        ("GET", f"/v1/messages/batches/{BATCH_ID}/results"),
    ]
    assert run.report("incomplete")["run_log"]["batch_id"] == BATCH_ID


def test_native_immutable_conflict_survives_matching_and_changed_retries(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    first = provider_row("C-1")
    other = provider_row("C-1", mutate=lambda answer: answer.update(control_objective="Different objective"))
    with pytest.raises(SystemExit, match="Failed requests: C-2"):
        run.run([first])
    original = run.receipt("C-1").read_bytes()

    for replay in (other, other, first):
        with pytest.raises(SystemExit, match="Conflicting immutable receipts"):
            run.run([replay, provider_row("C-2")], resume=True)
        assert run.report("incomplete")["failed_request_ids"] == ["C-1"]
        assert run.receipt("C-1").read_bytes() == original
    conflict, = run.checkpoint.glob("conflict-*.json")
    assert "Different objective" in load_json(conflict)["observed_receipt"]["raw_response"]
    assert any("Conflicting immutable receipts" in issue for issue in run.state["attempts"][-1]["batch_issues"])
    assert sum(method == "POST" for method, _ in run.calls) == 1


def test_native_distinct_duplicate_receipts_in_the_same_retrieval_are_conflicting(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    first = provider_row("C-1")
    other = provider_row("C-1", mutate=lambda answer: answer.update(control_objective="Different objective"))
    with pytest.raises(SystemExit, match="Conflicting immutable receipts"):
        run.run([first, other, provider_row("C-2")])
    original = run.receipt("C-1").read_bytes()
    with pytest.raises(SystemExit, match="Conflicting immutable receipts"):
        run.run([first, provider_row("C-2")], resume=True)
    assert run.receipt("C-1").read_bytes() == original


def test_native_identical_duplicate_can_recover_only_from_unambiguous_original(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    good = provider_row("C-1")
    with pytest.raises(SystemExit, match="Duplicate"):
        run.run([good, good, provider_row("C-2")])
    original = run.receipt("C-1").read_bytes()
    run.run([good, provider_row("C-2")], resume=True)
    assert run.report("complete")["expected_controls"] == 2
    assert not list(run.checkpoint.glob("hold-*.json"))
    assert run.receipt("C-1").read_bytes() == original


def test_native_case_distinct_request_ids_have_different_durable_filenames(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch, make_rcm("C-Alpha", "c-alpha"))
    with pytest.raises(SystemExit, match="Failed requests: c-alpha"):
        run.run([provider_row("C-Alpha")])
    original = run.receipt("C-Alpha").read_bytes()
    run.run([provider_row("c-alpha"), provider_row("C-Alpha")], resume=True)
    assert run.report("complete")["expected_controls"] == 2
    assert run.receipt("C-Alpha").name.casefold() != run.receipt("c-alpha").name.casefold()
    assert run.receipt("C-Alpha").read_bytes() == original
    assert load_json(run.receipt("c-alpha"))["custom_id"] == "c-alpha"


def test_native_duplicate_jsonl_envelope_fields_are_not_silently_accepted(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    ambiguous = (json.dumps(provider_row("C-2"))[:-1] + ', "custom_id": "C-2"}\n').encode()
    with pytest.raises(SystemExit, match="ambiguous or invalid JSON values"):
        run.run([provider_row("C-1"), ambiguous])
    assert run.report("incomplete")["failed_request_ids"] == ["C-2"]
    assert run.receipt("C-1").is_file()
