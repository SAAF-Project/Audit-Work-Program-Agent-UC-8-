"""Verify the editable Word export of a committed planning draft."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

from docx import Document
import pytest

from publication import Publication, artifact_paths
from test_contracts import DEMO, load_json
from test_native_batch import NativeBatch, provider_row
from test_review_workbook import run_demo
import word_output
import work_program_generator as wpg


def export(monkeypatch, output, destination):
    monkeypatch.setattr(sys, "argv", ["uc8", "--output", str(output), "--export-word", str(destination)])
    wpg.main()


@pytest.mark.parametrize("incomplete", [False, True])
def test_word_draft_is_bound_to_verified_report(tmp_path, monkeypatch, capsys, incomplete):
    output = tmp_path / "report.json"
    destination = tmp_path / "draft.docx"
    if incomplete:
        demo = wpg.call_demo_batch

        def partial(controls, auditors):
            answers, trace = demo(controls, auditors)
            missing = trace["requests"][0]["custom_id"]
            del answers[missing]
            trace["responses"] = [row for row in trace["responses"] if row["custom_id"] != missing]
            trace["batch_issues"] = ["=1+1 https://example.invalid/reference"]
            return answers, trace

        monkeypatch.setattr(wpg, "call_demo_batch", partial)
        with pytest.raises(SystemExit, match="incomplete run"):
            run_demo(monkeypatch, output)
    else:
        run_demo(monkeypatch, output)
    capsys.readouterr()

    publication = Publication(artifact_paths(output))
    snapshot = publication.verified_snapshot()
    before = {kind: path.read_bytes() for kind, path in snapshot.paths.items()}
    pointer = publication.current.readlink()
    read_bytes = Path.read_bytes
    reads = []

    def read_report_once(path):
        if path == snapshot.paths["json"]:
            reads.append(path)
            assert len(reads) == 1
        return read_bytes(path)

    with monkeypatch.context() as reader:
        reader.setattr(Path, "read_bytes", read_report_once)
        export(reader, output, destination)
    assert len(reads) == 1
    assert json.loads(capsys.readouterr().out) == {
        "artifact": str(destination.resolve()),
        "source_generation": snapshot.report["publication_generation"],
        "source_report_sha256": hashlib.sha256(before["json"]).hexdigest(),
        "docx_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
    }
    assert destination.stat().st_mode & 0o777 == 0o600

    document = Document(destination)
    values = [paragraph.text for paragraph in document.paragraphs]
    assert "PLANNING DRAFT" in values
    assert f"Generation status {snapshot.report['run_status'].upper()}" in values
    assert f"Publication generation {snapshot.report['publication_generation']}" in values
    assert f"Work program JSON SHA-256 {snapshot.report_sha256}" in values
    assert f"RCM SHA-256 {snapshot.report['input_provenance']['rcm_sha256']}" in values
    expected_pointers = []
    for index, entry in enumerate(snapshot.report["work_program"]):
        assert f"Control {entry['control_id']}" in values
        assert f"Risk ID {entry['risk_id']}" in values
        assert f"Request ID {entry['source']['request_id']}" in values
        assert f"RCM path {entry['source']['rcm_pointer']}" in values
        if "error" in entry:
            assert f"Unprocessed control {entry['error']}" in values
            expected_pointers.append(f"/work_program/{index}/error")
            continue
        for label, key in (
            ("Risk", "risk"),
            ("Significance", "significance"),
            ("Control description", "control"),
            ("Objective", "control_objective"),
            ("Control owner", "control_owner"),
            ("Control frequency", "control_frequency"),
        ):
            assert f"{label} {entry.get(key) or 'Not recorded'}" in values
        steps = [("test_of_design", entry["test_of_design"])]
        steps.extend((f"tests_of_effectiveness/{n}", step)
                     for n, step in enumerate(entry["tests_of_effectiveness"]))
        for path, step in steps:
            assert step["step"] in values
            assert f"Required skill {step['skill_required']}" in values
            assert f"Assigned to {step['assigned_to'] or 'Unassigned'}" in values
            expected_pointers.append(f"/work_program/{index}/{path}")
    assert [value.removeprefix("Report JSON pointer ") for value in values
            if value.startswith("Report JSON pointer ")] == expected_pointers
    assert len(document.tables[0].rows) == len(snapshot.report["resource_alert"]["resource_summary"]) + 1
    if incomplete:
        assert "=1+1 https://example.invalid/reference" in values
        assert any(p.startswith("Unprocessed control ") for p in values)
    with ZipFile(destination) as package:
        assert not any("vbaProject" in name for name in package.namelist())
        assert all(b'TargetMode="External"' not in package.read(name)
                   for name in package.namelist() if name.endswith(".rels"))

    assert publication.current.readlink() == pointer
    assert {kind: path.read_bytes() for kind, path in snapshot.paths.items()} == before


def test_word_draft_labels_unknown_control_context(tmp_path, monkeypatch):
    rcm = load_json(DEMO / "rcm.json")
    control = rcm["risks"][0]["stage2"]["controls"][0]
    control.update(description=None, control_owner=None, frequency=None)
    run = NativeBatch(tmp_path, monkeypatch, rcm=rcm)
    responses = []
    for candidate in wpg.flatten_rcm(rcm):
        if candidate["control_id"] == control["control_id"]:
            response = provider_row(
                candidate["control_id"], risk_id=candidate["risk_id"],
                mutate=lambda reply: reply.update(control_objective=None),
            )
        else:
            response = provider_row(candidate["control_id"], risk_id=candidate["risk_id"])
        responses.append(response)
    run.run(responses)
    assert run.report("complete")["work_program"][0]["control_objective"] is None
    destination = tmp_path / "draft.docx"
    export(monkeypatch, run.output, destination)
    paragraphs = [paragraph.text for paragraph in Document(destination).paragraphs]
    for label in ("Control description", "Control owner", "Control frequency", "Objective"):
        assert f"{label} Not recorded" in paragraphs


def test_word_export_refuses_an_unverified_source(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    path = tmp_path / "draft.docx"
    with pytest.raises(SystemExit, match="No verified generation"):
        export(monkeypatch, output, path)
    run_demo(monkeypatch, output)
    pinned = Publication(artifact_paths(output)).verified_paths()
    with pinned["excel"].open("ab") as workbook:
        workbook.write(b"altered outside the publication")
    with pytest.raises(SystemExit, match="artifact failed verification: excel"):
        export(monkeypatch, output, path)
    assert not path.exists()


def test_word_export_cannot_overwrite_or_write_into_the_publication(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    run_demo(monkeypatch, output)
    publication = Publication(artifact_paths(output))
    existing = tmp_path / "existing.docx"
    existing.write_bytes(b"existing file")
    dangling = tmp_path / "dangling.docx"
    dangling.symlink_to(tmp_path / "missing")
    for name in (existing, dangling):
        with pytest.raises(SystemExit, match="new output file"):
            export(monkeypatch, output, name)
    assert existing.read_bytes() == b"existing file"
    assert dangling.is_symlink()
    alternate_path = tmp_path / "current"
    alternate_path.symlink_to(publication.current, target_is_directory=True)
    with pytest.raises(SystemExit, match="outside UC8 checkpoints, publications and run locks"):
        export(monkeypatch, output, alternate_path / "draft.docx")
    for protected_name in (".Report.UC8-Publication", ".REPORT.UC8-BATCH", ".UC8-RUN.LOCK"):
        protected = tmp_path / "aux" / protected_name / "child"
        protected.mkdir(parents=True)
        destination = protected / "draft.docx"
        with pytest.raises(SystemExit, match="outside UC8 checkpoints, publications and run locks"):
            export(monkeypatch, output, destination)
        assert not destination.exists()


@pytest.mark.parametrize("failure", ["render", "in-use"])
def test_failed_word_export_leaves_no_partial_destination(tmp_path, monkeypatch, failure):
    output = tmp_path / "report.json"
    destination = tmp_path / "draft.docx"
    run_demo(monkeypatch, output)
    publication = Publication(artifact_paths(output))
    pointer = publication.current.readlink()
    if failure == "render":
        def abort_render(snapshot, staged):
            staged.write_bytes(b"partial output")
            raise OSError("render failure")

        monkeypatch.setattr(word_output, "_write_document", abort_render)
        message = "render failure"
    else:
        original_link = word_output.os.link

        def occupied(staged, output):
            output.write_bytes(b"simultaneous writer")
            original_link(staged, output)

        monkeypatch.setattr(word_output.os, "link", occupied)
        message = "new output file"
    with pytest.raises(SystemExit, match=message):
        export(monkeypatch, output, destination)
    assert not list(tmp_path.glob(".uc8-word-*"))
    assert publication.current.readlink() == pointer
    if failure == "render":
        assert not destination.exists()
    else:
        assert destination.read_bytes() == b"simultaneous writer"
