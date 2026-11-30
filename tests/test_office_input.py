"""Verify native Office files through the actual UC8 CLI and mocked transport."""

import hashlib
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook
import pytest

import office_input
import work_program_generator as uc8
from test_native_batch import NativeBatch, provider_row


RCM_COLUMNS = ("Risk ID", "Risk", "Inherent risk rating", "Control ID", "Control",
               "Control owner", "Frequency", "Source references", "Control significance")
RCM_ROWS = (
    ("R-1", "An approved record could be missing.", "High", "C-1", "Check approved records.",
     "Records Lead", "Daily", "SOURCE-1; SOURCE-2", "Key"),
    ("R-2", "A summary could be incomplete.", "Low", "C-1", "Compare summary counts.",
     "Reporting Lead", "Weekly", "SOURCE-3", "Non-Key"),
    ("R-1", "An approved record could be missing.", "High", "C-2", "Compare record IDs.",
     "", "Monthly", "SOURCE-1; SOURCE-2", "Key"),
)
AUDITOR_COLUMNS = ("Name", "Skills", "Available hours", "Seniority")
AUDITOR_ROWS = (
    ("Data Auditor", "data analysis; SQL", 0, "Senior"),
    ("Audit Analyst", "analysis; inspection", 20.5, "Junior"),
)


def xlsx(path, sheet_name, headers, rows, configure=lambda sheet: None):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = sheet_name
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    configure(sheet)
    workbook.save(path)


def docx(path, headers, rows, configure=lambda document, table: None):
    document = Document()
    document.add_heading("Synthetic RCM", level=1)
    document.add_paragraph("This example contains fictional data.")
    table = document.add_table(rows=0, cols=len(headers))
    for values in (headers, *rows):
        for cell, value in zip(table.add_row().cells, values):
            cell.text = value
    configure(document, table)
    document.save(path)


def cli(monkeypatch, rcm_path, resources, output):
    monkeypatch.setattr(sys, "argv", ["uc8", "--rcm", str(rcm_path), "--resources", str(resources),
                                      "--output", str(output)])
    uc8.main()


@pytest.mark.parametrize("extension", ["xlsx", "docx"])
def test_office_cli_preserves_exact_source_bytes_and_occurrences(tmp_path, monkeypatch, extension):
    run = NativeBatch(tmp_path, monkeypatch)
    run.rcm = tmp_path / f"rcm.{extension}"
    run.resources = tmp_path / "resources.xlsx"
    if extension == "xlsx":
        xlsx(run.rcm, "RCM", RCM_COLUMNS, RCM_ROWS)
    else:
        docx(run.rcm, RCM_COLUMNS, RCM_ROWS)
    xlsx(run.resources, "Auditors", AUDITOR_COLUMNS, AUDITOR_ROWS)
    before = run.rcm.read_bytes(), run.resources.read_bytes()
    _, parsed, _ = office_input.read_rcm(run.rcm)
    run.run([provider_row(control["control_id"], custom_id=uc8.request_id(control), risk_id=control["risk_id"])
             for control in reversed(uc8.flatten_rcm(parsed))], xlsx_layout="review")
    report = run.report("complete")
    expected_order = [("R-1", "C-1", 2), ("R-1", "C-2", 4), ("R-2", "C-1", 3)]
    assert len({row["custom_id"] for row in run.sent}) == len(expected_order)
    prefix = "office:xlsx:RCM!row=" if extension == "xlsx" else "office:docx:table=1/row="
    for entry, (risk_id, control_id, position) in zip(report["work_program"], expected_order):
        source = RCM_ROWS[position - 2]
        assert (entry["risk_id"], entry["control_id"]) == (risk_id, control_id)
        assert (entry["risk"], entry["significance"], entry["control"], entry["control_owner"],
                entry["control_frequency"]) == (source[1], source[2], source[4], source[5] or None, source[6])
        assert entry["source"]["upstream_references"] == source[7].split("; ") + [prefix + str(position)]
        assert entry["test_of_design"]["assigned_to"] == "Audit Analyst"
    assert len(report["work_program"]) == len(expected_order)
    assert [(a["auditor"], a["assigned_hours"], a["available_hours"])
            for a in report["resource_alert"]["resource_summary"]] == [
        ("Data Auditor", 0.0, 0), ("Audit Analyst", 18.0, 20.5)]
    assert report["input_provenance"] == {
        "rcm_sha256": hashlib.sha256(before[0]).hexdigest(),
        "resources_sha256": hashlib.sha256(before[1]).hexdigest(),
        "digest_basis": "file_bytes",
    }
    assert report["input_provenance"] == report["run_log"]["input_provenance"]
    assert (run.rcm.read_bytes(), run.resources.read_bytes()) == before


def test_native_excel_bytes_bind_provider_checkpoint(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    run.rcm = tmp_path / "rcm.xlsx"
    xlsx(run.rcm, "RCM", RCM_COLUMNS, RCM_ROWS[:1])
    with pytest.raises(SystemExit, match="incomplete run"):
        run.run()
    before = list(run.calls)
    original_report = run.output.read_bytes()
    _, original_projection, original_locations = office_input.read_rcm(run.rcm)
    # A workbook metadata edit changes the original bytes but not the RCM values.
    xlsx(run.rcm, "RCM", RCM_COLUMNS, RCM_ROWS[:1],
         lambda sheet: setattr(sheet.parent.properties, "title", "Reviewed source copy"))
    _, changed_projection, changed_locations = office_input.read_rcm(run.rcm)
    assert (changed_projection, changed_locations) == (original_projection, original_locations)
    with pytest.raises(SystemExit, match="Inputs, scope or request contract differ"):
        run.run([provider_row("C-1")], resume=True)
    assert run.calls == before
    assert run.output.read_bytes() == original_report


def test_office_row_limit_stops_before_provider(tmp_path, monkeypatch):
    rcm = tmp_path / "rcm.xlsx"
    resources = tmp_path / "resources.xlsx"
    output = tmp_path / "output" / "report.json"
    xlsx(rcm, "RCM", RCM_COLUMNS, RCM_ROWS)
    xlsx(resources, "Auditors", AUDITOR_COLUMNS, AUDITOR_ROWS)
    monkeypatch.setattr(office_input, "MAX_ROWS", 2)
    monkeypatch.setattr(uc8, "load_dotenv", lambda: pytest.fail("over-limit input reached provider configuration"))
    with pytest.raises(SystemExit, match="exceeds 2 data rows"):
        cli(monkeypatch, rcm, resources, output)
    assert not output.parent.exists()


def _show_hidden_style_ancestry(document, table):
    parent = document.styles.add_style("Masked parent", WD_STYLE_TYPE.CHARACTER)
    parent.font.hidden = True
    child = document.styles.add_style("Child style", WD_STYLE_TYPE.CHARACTER)
    child.base_style = parent
    table.cell(1, 2).paragraphs[0].runs[0].style = child


def _insert_word_symbol(document, table):
    run = table.cell(1, 4).paragraphs[0].add_run()
    symbol = OxmlElement("w:sym")
    symbol.set(qn("w:font"), "Symbol")
    symbol.set(qn("w:char"), "F0B3")
    run._r.append(symbol)


def _track_word_row_deletion(document, table):
    deletion = OxmlElement("w:del")
    deletion.set(qn("w:id"), "1")
    deletion.set(qn("w:author"), "Synthetic reviewer")
    table.rows[1]._tr.get_or_add_trPr().append(deletion)


@pytest.mark.parametrize("case,diagnostic", [
    ("missing-rating", "missing columns: inherent risk rating"),
    ("invalid-rating", "requires inherent risk rating"),
    ("duplicate-header", "repeats a column heading"),
    ("duplicate-occurrence", "repeats a control within the same risk"),
    ("conflicting-risk", "disagrees with a previous row"),
    ("formula", "formulas or merged cells"),
    ("hidden", "hidden rows or columns"),
    ("formatted-excel-hidden", "General or Text cell formatting"),
    ("formatted-hours-hidden", "General or Text cell formatting"),
    ("formatted-excel-row", "inherited row or column cell styles"),
    ("formatted-excel-column", "inherited row or column cell styles"),
    ("external", "external relationships"),
    ("multiple-sheets", "one worksheet"),
    ("nonnumeric-hours", "nonnegative numeric value"),
    ("merged-word", "plain text cells"),
    ("hidden-word", "hidden text formatting"),
    ("style-hidden-word", "hidden text formatting"),
    ("symbol-word", "special content"),
    ("tracked-deletion-word", "unresolved tracked revisions"),
    ("multiple-word-tables", "one top-level table"),
    ("malformed-package", "not a readable Office table"),
])
def test_office_intake_stops_before_provider_and_publication(tmp_path, monkeypatch, case, diagnostic):
    rcm = tmp_path / ("rcm.docx" if "word" in case else "rcm.xlsx")
    resources = tmp_path / "resources.xlsx"
    output = tmp_path / "output" / "report.json"
    headers, rows = RCM_COLUMNS, RCM_ROWS[:1]
    mutate_xlsx = lambda sheet: None
    mutate_auditors = lambda sheet: None
    auditor_rows = AUDITOR_ROWS
    if case == "missing-rating":
        headers = headers[:2] + headers[3:]
        rows = (rows[0][:2] + rows[0][3:],)
    if case == "invalid-rating":
        rows = (rows[0][:2] + ("Unknown",) + rows[0][3:],)
    if case == "duplicate-header":
        headers = headers + ("Risk ID",)
    if case == "duplicate-occurrence":
        rows = rows * 2
    if case == "conflicting-risk":
        rows = rows + (RCM_ROWS[-1][:2] + ("Low",) + RCM_ROWS[-1][3:],)
    if case == "formula":
        mutate_xlsx = lambda sheet: setattr(sheet["E2"], "value", "=1+1")
    if case == "hidden":
        mutate_xlsx = lambda sheet: setattr(sheet.row_dimensions[2], "hidden", True)
    if case == "formatted-excel-hidden":
        mutate_xlsx = lambda sheet: setattr(sheet["C2"], "number_format", ";;;")
    if case == "formatted-hours-hidden":
        mutate_auditors = lambda sheet: setattr(sheet["C3"], "number_format", ";;;")
    if case == "formatted-excel-row":
        mutate_xlsx = lambda sheet: setattr(sheet.row_dimensions[2], "number_format", ";;;")
    if case == "formatted-excel-column":
        mutate_xlsx = lambda sheet: setattr(sheet.column_dimensions["C"], "number_format", ";;;")
    if case == "external":
        mutate_xlsx = lambda sheet: setattr(sheet["H2"], "hyperlink", "https://example.invalid/ref")
    if case == "multiple-sheets":
        mutate_xlsx = lambda sheet: sheet.parent.create_sheet("Other")
    if case == "nonnumeric-hours":
        auditor_rows = (("Audit Analyst", "analysis", "20 hours", "Junior"),)

    if case == "merged-word":
        docx(rcm, headers, rows, lambda document, table: table.cell(1, 0).merge(table.cell(1, 1)))
    elif case == "hidden-word":
        docx(rcm, headers, rows, lambda document, table: setattr(
            table.cell(1, 2).paragraphs[0].runs[0].font, "hidden", True))
    elif case == "style-hidden-word":
        docx(rcm, headers, rows, _show_hidden_style_ancestry)
    elif case == "symbol-word":
        docx(rcm, headers, rows, _insert_word_symbol)
    elif case == "tracked-deletion-word":
        docx(rcm, headers, rows, _track_word_row_deletion)
    elif case == "multiple-word-tables":
        docx(rcm, headers, rows, lambda document, table: document.add_table(rows=1, cols=1))
    elif case == "malformed-package":
        rcm.write_bytes(b"Invalid Office package")
    else:
        xlsx(rcm, "RCM", headers, rows, mutate_xlsx)
    xlsx(resources, "Auditors", AUDITOR_COLUMNS, auditor_rows, mutate_auditors)
    monkeypatch.setattr(uc8, "load_dotenv", lambda: pytest.fail("invalid inputs reached provider configuration"))
    with pytest.raises(SystemExit, match=diagnostic):
        cli(monkeypatch, rcm, resources, output)
    assert not output.parent.exists()
