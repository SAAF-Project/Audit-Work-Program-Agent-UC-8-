"""Opt-in integration check against a reviewed local RCM Builder checkout."""

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from docx import Document
from jsonschema import Draft7Validator
import openpyxl
import pytest

import contracts
from publication import Publication, artifact_paths
import work_program_generator as uc8
from test_contracts import DEMO, load_json
from test_native_batch import NativeBatch, provider_row


@pytest.fixture(scope="module")
def producer_export(tmp_path_factory):
    producer = Path(os.environ["SAAF_RCM_REPO"]).resolve(strict=True)
    python = Path(os.environ["SAAF_RCM_PYTHON"])
    expected_revision = os.environ["SAAF_RCM_REVISION"]

    def git(*args):
        return subprocess.check_output(["git", "-C", producer, *args], text=True).strip()

    assert git("rev-parse", "--show-toplevel") == str(producer)
    assert git("rev-parse", "HEAD") == expected_revision
    assert not git("status", "--porcelain"), "The producer checkout must be clean"

    folder = tmp_path_factory.mktemp("synthetic-rcm-export")
    output = folder / "rcm.json"
    schema = producer / "outputs" / "schemas" / "rcm-schema.json"
    subprocess.run(
        [
            python, "-B", "tools/scripts/rcm_builder.py",
            "--input", "tests/fixtures/regression_input.json",
            "--it-matrix", "tests/fixtures/sample_it_matrix.json",
            "--schema", schema, "--out-json", output, "--out-md", folder / "rcm.md",
        ],
        cwd=producer, check=True, capture_output=True, text=True, timeout=30,
        env={"PATH": os.defpath, "PYTHONNOUSERSITE": "1"},
    )
    raw = output.read_bytes()
    data = contracts.strict_json(raw.decode("utf-8"))
    validator = Draft7Validator(load_json(schema), format_checker=Draft7Validator.FORMAT_CHECKER)
    validator.validate(data)
    assert data["rcm_version"] == "2.0.0"
    assert not git("status", "--porcelain")
    return raw, data, validator


def test_producer_export_transfers_each_occurrence(tmp_path, monkeypatch, capsys, producer_export):
    raw, data, _ = producer_export
    run = NativeBatch(tmp_path, monkeypatch, rcm=data, auditors=load_json(DEMO / "resources.json"))
    run.rcm.write_bytes(raw)
    controls = uc8.flatten_rcm(data)
    responses = [
        provider_row(control["control_id"], custom_id=uc8.request_id(control), risk_id=control["risk_id"])
        for control in reversed(controls)
    ]
    run.run(responses, xlsx_layout="review")
    report = run.report("complete")

    expected = {}
    for risk_index, risk in enumerate(data["risks"]):
        for control_index, control in enumerate(risk["stage2"]["controls"]):
            pointer = f"/risks/{risk_index}/stage2/controls/{control_index}"
            expected[pointer] = (
                risk["risk_id"], control["control_id"], control["description"],
                risk["stage1"]["source_references"],
            )
    assert expected
    actual = {
        row["source"]["rcm_pointer"]: (
            row["risk_id"], row["control_id"], row["control"], row["source"]["upstream_references"],
        )
        for row in report["work_program"]
    }
    assert actual == expected
    assert any({"R-01", "R-02"} <= set(refs) for _, _, _, refs in actual.values())
    assert len(report["work_program"]) == len(expected) == len(run.sent) == report["expected_controls"]
    assert len({request["custom_id"] for request in run.sent}) == len(expected)
    assert report["input_provenance"]["rcm_sha256"] == hashlib.sha256(raw).hexdigest()
    assert run.rcm.read_bytes() == raw
    paths = Publication(artifact_paths(run.output)).verified_paths()
    workbook = openpyxl.load_workbook(paths["excel"], read_only=True)
    try:
        assert workbook.sheetnames == ["Summary", "Work Program", "Resource Summary", "Quality Alerts"]
        rows = workbook["Work Program"].values
        headings = next(rows)
        designs = {}
        for values in rows:
            row = dict(zip(headings, values))
            if row["Test Type"] == "Design":
                designs[row["RCM Path"]] = (row["Risk ID"], row["Control ID"], row["Request ID"])
        assert designs == {row["source"]["rcm_pointer"]: (
            row["risk_id"], row["control_id"], row["source"]["request_id"]
        ) for row in report["work_program"]}
        summary = dict(workbook["Summary"].values)
        assert summary["Publication generation"] == report["publication_generation"]
        assert summary["RCM SHA-256"] == report["input_provenance"]["rcm_sha256"]
    finally:
        workbook.close()
    word = tmp_path / "draft.docx"
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["uc8", "--output", str(run.output), "--export-word", str(word)])
    uc8.main()
    receipt = json.loads(capsys.readouterr().out)
    assert receipt["source_generation"] == report["publication_generation"]
    assert receipt["source_report_sha256"] == hashlib.sha256(paths["json"].read_bytes()).hexdigest()
    assert receipt["docx_sha256"] == hashlib.sha256(word.read_bytes()).hexdigest()
    paragraphs = [paragraph.text for paragraph in Document(word).paragraphs]
    assert "PLANNING DRAFT" in paragraphs
    assert f"RCM SHA-256 {hashlib.sha256(raw).hexdigest()}" in paragraphs
    assert [value.removeprefix("RCM path ") for value in paragraphs if value.startswith("RCM path ")] == [
        row["source"]["rcm_pointer"] for row in report["work_program"]
    ]
    print(f"Source revision {os.environ['SAAF_RCM_REVISION']}: {len(data['risks'])} risks, {len(expected)} transferred occurrences")


def test_duplicate_control_is_refused_before_provider(tmp_path, monkeypatch, producer_export):
    _, data, validator = producer_export
    ambiguous = copy.deepcopy(data)
    controls = next(risk["stage2"]["controls"] for risk in ambiguous["risks"] if risk["stage2"]["controls"])
    controls.append(copy.deepcopy(controls[0]))
    validator.validate(ambiguous)

    run = NativeBatch(tmp_path, monkeypatch, rcm=ambiguous, auditors=load_json(DEMO / "resources.json"))
    with pytest.raises(SystemExit, match="duplicate control ID"):
        run.run()
    assert run.calls == []
    assert not run.checkpoint.exists()
    assert not (tmp_path / ".report.uc8-publication").exists()
    assert not list(tmp_path.glob("report*"))
