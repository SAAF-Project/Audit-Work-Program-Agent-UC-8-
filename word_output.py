"""Export an editable Word view of a verified UC8 planning draft."""

import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from docx import Document
from docx.shared import Mm, Pt, RGBColor

from batch_state import sync_directory
from publication import Publication, VerifiedPublication, sha256, sync_file

XML_REJECTED = re.compile(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def _text(value) -> str:
    return XML_REJECTED.sub(lambda match: f"\\u{ord(match[0]):04x}", str(value))


def _field(document, label, value):
    if value is not None and value != "":
        paragraph = document.add_paragraph()
        paragraph.add_run(f"{label} ").bold = True
        paragraph.add_run(_text(value))


def _step(document, title, step, pointer):
    document.add_heading(title, level=3)
    document.add_paragraph(_text(step["step"]))
    for label, key in (
        ("Methodology", "methodology"),
        ("Evidence", "evidence"),
        ("Pass criteria", "pass_criteria"),
        ("Estimated hours", "estimated_hours"),
        ("Required skill", "skill_required"),
        ("Population", "population"),
        ("Proposed CAAT tool", "caat_tool"),
        ("Proposed CAAT approach", "caat_pseudocode"),
    ):
        _field(document, label, step.get(key))
    _field(document, "Assigned to", step["assigned_to"] if step["assigned_to"] is not None else "Unassigned")
    sampling = step.get("sampling_approach") or {}
    for label, key in (("Sampling method", "method"), ("Sample size", "sample_size"), ("Sampling rationale", "rationale")):
        _field(document, label, sampling.get(key))
    _field(document, "Report JSON pointer", pointer)


def _write_document(snapshot: VerifiedPublication, target: Path) -> None:
    report = snapshot.report
    document = Document()
    document.core_properties.title = "Audit Work Program"
    document.core_properties.author = "UC8"
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.bottom_margin = Mm(18)
    section.left_margin = section.right_margin = Mm(21)
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(4)
    title = document.styles["Title"]
    title.font.name = "Calibri"
    title.font.size = Pt(28)
    title.font.color.rgb = RGBColor.from_string("000000")

    document.add_heading("Audit Work Program", level=0)
    document.add_paragraph("PLANNING DRAFT", style="Subtitle")
    document.add_paragraph("Auditor and CAE review are required before fieldwork.")
    _field(document, "Generation status", report["run_status"].upper())
    _field(document, "Scope period", report["scope_period"])
    _field(document, "Mode", "Synthetic demo" if report["mode"] == "demo" else "Provider-generated draft")
    _field(document, "Expected control occurrences", report["expected_controls"])
    _field(document, "Failed requests", ", ".join(report["failed_request_ids"]) or "None")
    _field(document, "Publication generation", report["publication_generation"])
    _field(document, "Work program JSON SHA-256", snapshot.report_sha256)
    provenance = report["input_provenance"]
    _field(document, "RCM SHA-256", provenance["rcm_sha256"])
    if context_digest := provenance.get("rcm_context_sha256"):
        _field(document, "RCM context SHA-256", context_digest)
    _field(document, "Resource directory SHA-256", provenance["resources_sha256"])
    _field(document, "Assignment policy SHA-256", provenance.get("assignment_policy_sha256"))
    if population_digest := provenance.get("population_evidence_sha256"):
        _field(document, "Population evidence SHA-256", population_digest)
    _field(document, "Input digest basis", provenance["digest_basis"])
    if report["batch_issues"]:
        document.add_heading("Generation issues", level=1)
        for issue in report["batch_issues"]:
            document.add_paragraph(_text(issue), style="List Bullet")

    document.add_heading("Proposed work", level=1)
    for index, entry in enumerate(report["work_program"]):
        source = entry["source"]
        pointer = f"/work_program/{index}"
        document.add_heading(_text(f"Control {entry['control_id']}"), level=2)
        _field(document, "Risk ID", entry["risk_id"])
        _field(document, "Request ID", source["request_id"])
        _field(document, "RCM path", source["rcm_pointer"])
        _field(document, "Upstream references", ", ".join(source.get("upstream_references", [])))
        if "error" in entry:
            _field(document, "Unprocessed control", entry["error"])
            _field(document, "Report JSON pointer", f"{pointer}/error")
            continue
        for label, key in (
            ("Risk", "risk"),
            ("Significance", "significance"),
            ("Control description", "control"),
            ("Objective", "control_objective"),
            ("Control owner", "control_owner"),
            ("Control frequency", "control_frequency"),
        ):
            _field(document, label, entry.get(key) or "Not recorded")
        _field(document, "Sufficiency flags", ", ".join(entry["sufficiency_flags"]))
        _step(document, "Test of design", entry["test_of_design"], f"{pointer}/test_of_design")
        for step_index, step in enumerate(entry["tests_of_effectiveness"]):
            _step(document, f"Test of effectiveness {step_index + 1}", step,
                  f"{pointer}/tests_of_effectiveness/{step_index}")

    document.add_heading("Resource summary", level=1)
    resources = report["resource_alert"]
    table = document.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    for cell, label in zip(table.rows[0].cells, ("Auditor", "Assigned hours", "Available hours", "Status", "Delta hours")):
        cell.paragraphs[0].add_run(label).bold = True
    for resource in resources["resource_summary"]:
        keys = ("auditor", "assigned_hours", "available_hours", "status", "delta")
        for cell, key in zip(table.add_row().cells, keys):
            cell.text = _text(resource[key])
    for alert in resources["alerts"]:
        document.add_paragraph(_text(alert), style="List Bullet")
    document.save(target)


def export_word(publication: Publication, destination: Path) -> dict[str, str]:
    """Create a new private derivative without changing the source generation."""
    if destination.suffix.lower() != ".docx":
        raise ValueError("--export-word must name a .docx file.")
    parent = destination.parent.resolve(strict=True)
    components = [part.casefold() for part in parent.parts]
    if not parent.is_dir() or any(
        part == ".uc8-run.lock" or part.endswith((".uc8-batch", ".uc8-publication"))
        for part in components
    ):
        raise ValueError("Choose an existing directory outside UC8 checkpoints, publications and run locks.")
    destination = parent / destination.name
    if destination.exists() or destination.is_symlink():
        raise ValueError("The Word export requires a new output file.")
    snapshot = publication.verified_snapshot()
    with TemporaryDirectory(prefix=".uc8-word-", dir=parent) as directory:
        staged = Path(directory) / "work_program.docx"
        _write_document(snapshot, staged)
        sync_file(staged)
        digest = sha256(staged)
        try:
            os.link(staged, destination)
        except FileExistsError as exc:
            raise ValueError("The Word export requires a new output file.") from exc
    sync_directory(parent)
    return {
        "artifact": str(destination),
        "source_generation": snapshot.report["publication_generation"],
        "source_report_sha256": snapshot.report_sha256,
        "docx_sha256": digest,
    }
