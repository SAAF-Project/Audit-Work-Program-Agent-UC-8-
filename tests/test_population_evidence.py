"""Verify the opt-in source count through the local CLI and mock transport."""

from hashlib import sha256
import json

import pytest

import contracts
from population_evidence import SAMPLE_TOO_SMALL, needs_small_sample_review
from test_native_batch import NativeBatch, provider_row
import work_program_generator as wpg


POPULATION = "Synthetic system export reconciled for Jan-Dec 2025."


def source_file(run, size, **overrides):
    row = {
        "rcm_pointer": "/risks/0/stage2/controls/0",
        "population": POPULATION,
        "source_ref": "approved-synthetic-source",
        "record_ids": [f"private-synthetic-{index}" for index in range(size)],
    }
    doc = {
        "version": 1,
        "rcm_sha256": sha256(run.rcm.read_bytes()).hexdigest(),
        "scope_period": "Jan-Dec 2025",
        "populations": [row],
    }
    doc.update(overrides)
    path = run.rcm.with_name("population.json")
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


@pytest.mark.parametrize(("size", "description", "rationale", "flag"), [
    (100, POPULATION, " \t", False),
    (101, POPULATION, "", True),
    (101, POPULATION, "Stratification reviewed.", False),
    (100, "A distinct export for Jan-Dec 2025.", "", True),
    (None, POPULATION, "", True),
])
def test_native_population_threshold_and_unknown_scope(tmp_path, monkeypatch, size, description, rationale, flag):
    monkeypatch.setattr(wpg, "load_dotenv", lambda: None)
    monkeypatch.setenv("AUDIT_SCOPE_PERIOD", "Jan-Dec 2025")
    run = NativeBatch(tmp_path, monkeypatch)

    def small_sample(answer):
        answer["tests_of_effectiveness"][0].update(
            population=description,
            sampling_approach={"method": "random", "sample_size": 24.0 if size == 101 else 24,
                               "rationale": rationale},
        )

    source = source_file(run, size) if size is not None else None
    run.run([provider_row("C-1", mutate=small_sample), provider_row("C-2")], population_evidence=source)
    report = run.report("complete")
    assert (SAMPLE_TOO_SMALL in report["work_program"][0]["sufficiency_flags"]) is flag
    assert "private-synthetic-" not in json.dumps(run.sent + [report])
    assert "approved-synthetic-source" not in json.dumps(run.sent + [report])
    if source is not None:
        digest = sha256(source.read_bytes()).hexdigest()
        assert report["input_provenance"]["population_evidence_sha256"] == digest
        assert run.state["input_provenance"]["population_evidence_sha256"] == digest
        assert digest in run.output.with_suffix(".md").read_text(encoding="utf-8")
    else:
        assert "population_evidence_sha256" not in report["input_provenance"]


@pytest.mark.parametrize("problem", ("rcm", "period", "duplicate", "pointer", "malformed"))
def test_invalid_population_input_cannot_submit_or_publish(tmp_path, monkeypatch, problem):
    monkeypatch.setattr(wpg, "load_dotenv", lambda: None)
    monkeypatch.setenv("AUDIT_SCOPE_PERIOD", "Jan-Dec 2025")
    run = NativeBatch(tmp_path, monkeypatch)
    source = source_file(run, 100)
    data = json.loads(source.read_text())
    if problem == "rcm":
        data["rcm_sha256"] = "0" * 64
    elif problem == "period":
        data["scope_period"] = "Jan-Dec 2024"
    elif problem == "duplicate":
        data["populations"][0]["record_ids"].append(" private-synthetic-0")
    elif problem == "pointer":
        data["populations"][0]["rcm_pointer"] = "/risks/999/stage2/controls/0"
    else:
        data["populations"][0]["record_ids"] = True
    source.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(SystemExit, match="[Pp]opulation evidence"):
        run.run(population_evidence=source)
    assert run.calls == []
    assert not run.output.exists()


def test_file_digest_and_evidence_cannot_bind_another_rcm_object(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    evidence = source_file(run, 100)
    rcm = json.loads(run.rcm.read_text())
    roster = json.loads(run.resources.read_text())
    provenance = contracts.fingerprints(run.rcm.read_bytes(), run.resources.read_bytes(), "file_bytes")
    rcm["risks"][0]["stage1"]["risk_statement"] = "Different synthetic risk"
    monkeypatch.setattr(wpg, "call_claude_batch", lambda *args: pytest.fail("unbound source cannot submit"))
    with pytest.raises(ValueError, match="requires the exact authoritative RCM JSON bytes"):
        wpg.generate_work_program(
            rcm, roster, input_provenance=provenance,
            population_evidence_bytes=evidence.read_bytes(), population_rcm_bytes=run.rcm.read_bytes(),
        )


def test_population_reader_refuses_invalid_size_after_an_earlier_flag():
    steps = [{"sampling_approach": {"sample_size": size}} for size in (24, 0)]
    with pytest.raises(ValueError, match="Sample size must be at least one"):
        needs_small_sample_review(steps, "/risks/0/stage2/controls/0", {})
