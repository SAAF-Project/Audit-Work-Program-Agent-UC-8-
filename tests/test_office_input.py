"""Verify native Office files through the actual UC8 CLI and mocked transport."""

import hashlib
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook, load_workbook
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


def cli(monkeypatch, rcm_path, resources, output, *options):
    monkeypatch.setattr(sys, "argv", ["uc8", "--rcm", str(rcm_path), "--resources", str(resources),
                                      "--output", str(output), *options])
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


def context_fixture(run, extension="xlsx"):
    run.rcm = run.rcm.with_suffix(f".{extension}")
    columns = RCM_COLUMNS + (
        "Risk category", "Execution type", "Control nature", "Evidence type",
        "Recorded design effectiveness", "IT control reliability",
    )
    rows = (
        RCM_ROWS[0] + ("Operational", "Automated", "Detective", "System report", "Effective", "Unreliable"),
        RCM_ROWS[1] + ("Reporting", "Manual", "Preventive", "Approval", "Needs review", ""),
        RCM_ROWS[2] + ("Operational", "Manual", "Detective", "Checklist", "", ""),
    )
    if extension == "docx":
        docx(run.rcm, columns, rows)
    else:
        xlsx(run.rcm, "RCM", columns, rows)
    _, context, locations = office_input.read_rcm(run.rcm)
    context["uc6_evidence_binding"] = {
        "contract": "saaf.uc6-it-matrix/v2", "draft_sha256": "1" * 64, "inventory_sha256": "2" * 64,
    }
    risk = context["risks"][0]
    control = risk["stage2"]["controls"][0]
    assessment = risk["stage3"]["controls_it_assessment"][0]
    for item in context["risks"]:
        for entry in item["stage2"]["controls"]:
            entry["it_dependent"] = False
    control.update(it_dependent=True, how="Inspect the synthetic report reconciliation.")
    assessment.update(
        system_name="Training ledger", report_name="Synthetic exceptions",
        ipe_validation_level="Weak", itgc_dependency_type=["Operations"],
    )
    risk["stage1"]["source_references"].reverse()
    risk["stage2"]["controls"].reverse()
    context["risks"].reverse()
    return context, locations


@pytest.mark.parametrize("extension", ["xlsx", "docx"])
def test_office_context_matches_json_plans_and_records_physical_locations(tmp_path, monkeypatch, extension):
    office_folder, json_folder = tmp_path / "office", tmp_path / "json"
    office_folder.mkdir()
    json_folder.mkdir()
    office_run = NativeBatch(office_folder, monkeypatch)
    context, locations = context_fixture(office_run, extension)
    json_run = NativeBatch(json_folder, monkeypatch, rcm=context)
    context_bytes = json_run.rcm.read_bytes()
    office_bytes = office_run.rcm.read_bytes()
    responses = [
        provider_row(control["control_id"], custom_id=uc8.request_id(control), risk_id=control["risk_id"])
        for control in uc8.flatten_rcm(context)
    ]
    json_run.run(responses)
    reads = []
    read_bytes = Path.read_bytes

    def count_context_reads(path):
        if path == json_run.rcm:
            reads.append(path)
        return read_bytes(path)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "read_bytes", count_context_reads)
        office_run.run(responses, rcm_context=json_run.rcm, xlsx_layout="review")
    assert reads == [json_run.rcm]
    office_digest = hashlib.sha256(office_bytes).hexdigest()
    context_digest = hashlib.sha256(context_bytes).hexdigest()
    plain = json_run.report("complete")
    assert plain["input_provenance"]["rcm_sha256"] == context_digest
    assert "rcm_context_sha256" not in plain["input_provenance"]

    bound = office_run.report("complete")
    assert bound["input_provenance"] == {
        **plain["input_provenance"], "rcm_sha256": office_digest, "rcm_context_sha256": context_digest,
    }
    assert office_run.state["input_provenance"] == bound["input_provenance"]
    assert bound["run_log"]["input_provenance"] == bound["input_provenance"]
    assert (office_run.rcm.read_bytes(), json_run.rcm.read_bytes()) == (office_bytes, context_bytes)

    for from_json, from_office in zip(plain["work_program"], bound["work_program"], strict=True):
        occurrence = (from_json["risk_id"], from_json["control_id"])
        source = from_json["source"]
        assert from_office == {
            **from_json,
            "source": {**source, "upstream_references": [*source["upstream_references"], locations[occurrence]]},
        }
    assert bound["resource_alert"] == plain["resource_alert"]
    prompt = bound["run_log"]["requests"][2]["user_prompt"]
    request = json.loads(prompt.split("<rcm_entry>", 1)[1].split("</rcm_entry>", 1)[0])
    assert request["it_dependency_context"] == {
        "system_name": "Training ledger", "report_name": "Synthetic exceptions",
        "ipe_validation_level": "Weak", "itgc_dependency_types": ["Operations"],
        "control_procedure": "Inspect the synthetic report reconciliation.",
    }
    assert request["source"] == bound["work_program"][2]["source"]
    assert request["source"]["rcm_pointer"] == "/risks/1/stage2/controls/1"
    assert request["source"]["upstream_references"] == ["SOURCE-2", "SOURCE-1", locations[("R-1", "C-1")]]
    assert f"RCM context SHA-256: `{context_digest}`" in office_run.output.with_suffix(".md").read_text()
    workbook = load_workbook(office_run.output.with_suffix(".xlsx"))
    assert dict(workbook["Summary"].values)["RCM context SHA-256"] == context_digest
    workbook.close()
    word_path = office_folder / "review.docx"
    monkeypatch.setattr(sys, "argv", ["uc8", "--output", str(office_run.output), "--export-word", str(word_path)])
    uc8.main()
    assert f"RCM context SHA-256 {context_digest}" in [p.text for p in Document(word_path).paragraphs]


def test_unbound_json_keeps_legacy_prompt_and_digest_contract(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    raw = run.rcm.read_bytes()
    run.run([provider_row("C-1"), provider_row("C-2")])
    report = run.report("complete")
    assert report["input_provenance"] == {
        "rcm_sha256": hashlib.sha256(raw).hexdigest(),
        "resources_sha256": hashlib.sha256(run.resources.read_bytes()).hexdigest(),
        "digest_basis": "file_bytes",
    }
    assert all("it_dependency_context" not in request["user_prompt"] for request in report["run_log"]["requests"])
    assert run.rcm.read_bytes() == raw


@pytest.mark.parametrize("case, diagnostic", [
    ("risk_statement", "risk statement"),
    ("risk_category", "risk category"),
    ("source_references", "source references"),
    ("inherent_risk_rating", "inherent risk rating"),
    ("description", "control"),
    ("control_owner", "control owner"),
    ("frequency", "frequency"),
    ("execution_type", "execution type"),
    ("nature", "control nature"),
    ("evidence_type", "evidence type"),
    ("significance", "control significance"),
    ("control_design_effectiveness", "recorded design effectiveness"),
    ("control_reliability", "it control reliability"),
    ("missing-office-control", "missing authoritative risk/control occurrence"),
    ("extra-office-control", "unexpected risk/control occurrence"),
    ("missing-binding-provenance", "inventory_sha256"),
    ("bad-binding-provenance", "uc6_evidence_binding/inventory_sha256"),
    ("missing-it-indicator", "it_dependent"),
    ("missing-it-context", "report_name"),
    ("blank-na-system", "system_name"),
    ("blank-weak-report", "report_name"),
    ("blank-none-report", "report_name"),
    ("invalid-json", "duplicate JSON key"),
])
def test_office_context_fails_before_provider_or_publication(tmp_path, monkeypatch, case, diagnostic):
    run = NativeBatch(tmp_path, monkeypatch)
    context, _ = context_fixture(run)
    risk = context["risks"][1]
    control = risk["stage2"]["controls"][1]
    assessment = risk["stage3"]["controls_it_assessment"][0]
    if case == "source_references":
        risk["stage1"]["source_references"].append("SOURCE-1")
    elif case in {"risk_statement", "risk_category"}:
        risk["stage1"][case] = "Changed risk field"
    elif case == "inherent_risk_rating":
        risk["stage2"][case] = "Low"
    elif case == "control_reliability":
        assessment[case] = "Reliable"
    elif case == "missing-office-control":
        risk["stage2"]["controls"].append({"control_id": "C-NEW", "it_dependent": False})
    elif case == "extra-office-control":
        risk["stage2"]["controls"].pop(0)
    elif case == "missing-binding-provenance":
        del context["uc6_evidence_binding"]["inventory_sha256"]
    elif case == "bad-binding-provenance":
        context["uc6_evidence_binding"]["inventory_sha256"] += "\n"
    elif case == "missing-it-indicator":
        del control["it_dependent"]
    elif case == "missing-it-context":
        del assessment["report_name"]
    elif case == "blank-na-system":
        assessment.update(system_name=" \t", report_name="", ipe_validation_level="N/A")
    elif case == "blank-weak-report":
        assessment["report_name"] = ""
    elif case == "blank-none-report":
        assessment.update(report_name=" \t", ipe_validation_level="None")
    elif case != "invalid-json":
        control[case] = "Non-Key" if case == "significance" else "Changed control field"
    path = tmp_path / "context.json"
    raw = '{"rcm_version":"2.0.0",' + json.dumps(context)[1:] if case == "invalid-json" else json.dumps(context)
    path.write_text(raw, encoding="utf-8")
    monkeypatch.setattr(uc8, "load_dotenv", lambda: pytest.fail("invalid inputs reached provider configuration"))
    with pytest.raises(SystemExit, match=diagnostic):
        cli(monkeypatch, run.rcm, run.resources, run.output, "--rcm-context", str(path))
    assert not run.output.exists()
    assert not run.checkpoint.exists()


def test_bound_context_accepts_deliberately_empty_names_for_na_ipe(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    context, _ = context_fixture(run)
    generated_risk, mapped_risk = context["risks"]
    generated_risk["stage1"]["uc6_generated"] = True
    followup = generated_risk["stage2"]["controls"][0]
    followup["how"] = "Collect the approved ITGC review."
    mapped = mapped_risk["stage3"]["controls_it_assessment"][0]
    mapped.update(ipe_validation_level="N/A", report_name="")
    generated_risk["stage3"]["controls_it_assessment"] = [{
        **mapped, "control_id": followup["control_id"], "system_name": "", "itgc_dependency_type": [],
    }]
    run.rcm = tmp_path / "rcm.json"
    run.rcm.write_text(json.dumps(context), encoding="utf-8")
    responses = [
        provider_row(control["control_id"], custom_id=uc8.request_id(control), risk_id=control["risk_id"])
        for control in uc8.flatten_rcm(context)
    ]
    run.run(responses)
    assert run.report("complete")


def test_context_bytes_bind_resume_even_when_only_json_whitespace_changes(tmp_path, monkeypatch):
    run = NativeBatch(tmp_path, monkeypatch)
    context, _ = context_fixture(run)
    path = tmp_path / "context.json"
    original = json.dumps(context).encode()
    path.write_bytes(original)
    with pytest.raises(SystemExit, match="incomplete run"):
        run.run(rcm_context=path)
    prior_calls, prior_report = list(run.calls), run.output.read_bytes()
    assert run.state["input_provenance"]["rcm_context_sha256"] == hashlib.sha256(original).hexdigest()
    for supplied in (path, None):
        path.write_bytes(original + b"\n")
        with pytest.raises(SystemExit, match="Inputs, scope or request contract differ"):
            run.run(resume=True, rcm_context=supplied)
        assert run.calls == prior_calls
        assert run.output.read_bytes() == prior_report
    path.write_bytes(original)
    responses = [
        provider_row(control["control_id"], custom_id=uc8.request_id(control), risk_id=control["risk_id"])
        for control in uc8.flatten_rcm(context)
    ]
    run.run(responses, resume=True, rcm_context=path)
    assert run.report("complete")
    assert [method for method, _ in run.calls].count("POST") == 1


@pytest.mark.parametrize("options, diagnostic", [
    ([], "--rcm-context requires --rcm"),
    (["--rcm", "source.json"], "--rcm-context requires --rcm"),
    (["--demo"], "--rcm-context requires --rcm"),
    (["--verify-publication"], "can only be combined with --output"),
    (["--export-word", "draft.docx"], "can only be combined with --output"),
])
def test_context_argument_requires_office_provider_generation(monkeypatch, capsys, options, diagnostic):
    monkeypatch.setattr(sys, "argv", ["uc8", "--rcm-context", "context.json", *options])
    with pytest.raises(SystemExit) as exc:
        uc8.main()
    assert exc.value.code == 2
    assert diagnostic in capsys.readouterr().err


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
