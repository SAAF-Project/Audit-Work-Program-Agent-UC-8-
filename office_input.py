"""Read UC8's tabular Office inputs as snapshots of the existing JSON contracts."""

from io import BytesIO
from math import isfinite
from pathlib import Path
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from lxml import etree
from openpyxl import load_workbook


MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_EXPANDED_BYTES = 32 * 1024 * 1024
MAX_PARTS = 256
MAX_ROWS = 2_000

RCM_REQUIRED = ("risk id", "risk", "inherent risk rating", "control id")
RCM_OPTIONAL = (
    "risk category", "source references", "control", "control owner", "frequency",
    "execution type", "control nature", "evidence type", "control significance",
    "recorded design effectiveness", "it control reliability",
)
RCM_CONTROL_COLUMNS = (
    ("description", "control"), ("control_owner", "control owner"), ("frequency", "frequency"),
    ("execution_type", "execution type"), ("nature", "control nature"),
    ("evidence_type", "evidence type"), ("significance", "control significance"),
    ("control_design_effectiveness", "recorded design effectiveness"),
)
RESOURCE_REQUIRED = ("name", "skills", "available hours")
RESOURCE_OPTIONAL = ("seniority",)
CONTENT_TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
RELATIONSHIPS = "http://schemas.openxmlformats.org/package/2006/relationships"
WORKSHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
MAX_COLUMNS = len(RCM_REQUIRED) + len(RCM_OPTIONAL)
WORD_HIDDEN_FORMATS = ("vanish", "webHidden", "specVanish")


def _read_bytes(path: Path) -> bytes:
    with path.open("rb") as file:
        raw = file.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("Office input exceeds the 8 MiB file limit.")
    return raw


def _xml(payload):
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    element = etree.fromstring(payload, parser=parser)
    if element.getroottree().docinfo.doctype:
        raise ValueError("Office XML must not declare a document type.")
    return element


def _check_package(package):
    parts = package.infolist()
    if len(parts) > MAX_PARTS or sum(part.file_size for part in parts) > MAX_EXPANDED_BYTES:
        raise ValueError("Office package exceeds its expanded-size or part limit.")
    names = {part.filename.casefold() for part in parts}
    if len(names) != len(parts) or any(part.flag_bits & 1 for part in parts):
        raise ValueError("Office package contains duplicate or encrypted parts.")
    types = _xml(package.read("[Content_Types].xml"))
    content_types = [part.get("ContentType", "").casefold() for part in types]
    if any("macroenabled" in ct or "vbaproject" in ct for ct in content_types) or any(
        name.startswith(("word/embeddings/", "xl/embeddings/", "xl/externallinks/"))
        for name in names
    ):
        raise ValueError("Office input must contain data only, without macros or embedded objects.")
    for part in parts:
        if part.filename.casefold().endswith(".rels"):
            relations = _xml(package.read(part))
            if any(link.get("TargetMode") == "External"
                   for link in relations.findall(f"{{{RELATIONSHIPS}}}Relationship")):
                raise ValueError("Office input must not contain external relationships.")
    return types


def _check_excel_visibility(sheet):
    for kind, dimension, style in (("row", "ht", "s"), ("col", "width", "style")):
        for node in sheet.iter(f"{{{WORKSHEET}}}{kind}"):
            if node.get("hidden") in {"1", "true"} or float(node.get(dimension, "1")) <= 0:
                raise ValueError("Excel input must not contain hidden rows or columns.")
            if node.get(style) not in {None, "0"}:
                raise ValueError("Excel input must not use inherited row or column cell styles.")
    sheet_format = sheet.find(f"{{{WORKSHEET}}}sheetFormatPr")
    if sheet_format is not None and (
        sheet_format.get("zeroHeight") in {"1", "true"}
        or float(sheet_format.get("defaultRowHeight", "1")) <= 0
        or float(sheet_format.get("defaultColWidth", "1")) <= 0
    ):
        raise ValueError("Excel input must not contain hidden rows or columns.")
    if sheet.find(f".//{{{WORKSHEET}}}conditionalFormatting") is not None:
        raise ValueError("Excel input must not contain conditional formatting.")


def _xlsx(raw, sheet_name):
    with ZipFile(BytesIO(raw)) as package:
        types = _check_package(package)
        worksheet_parts = [
            item.get("PartName", "").lstrip("/")
            for item in types.findall(f"{{{CONTENT_TYPES}}}Override")
            if item.get("ContentType", "").endswith(".worksheet+xml")
        ]
        if len(worksheet_parts) != 1:
            raise ValueError(f"Excel input must contain one worksheet named {sheet_name!r}.")
        sheet_xml = _xml(package.read(worksheet_parts[0]))
        for kind in ("mergeCell", "f"):
            if sheet_xml.find(f".//{{{WORKSHEET}}}{kind}") is not None:
                raise ValueError("Excel input must not contain formulas or merged cells.")
        _check_excel_visibility(sheet_xml)
    workbook = load_workbook(BytesIO(raw), read_only=True, data_only=False, keep_links=False)
    try:
        if workbook.sheetnames != [sheet_name] or workbook[sheet_name].sheet_state != "visible":
            raise ValueError(f"Excel input must contain one visible worksheet named {sheet_name!r}.")
        sheet = workbook[sheet_name]
        sheet.reset_dimensions()
        for position, row in enumerate(sheet.iter_rows(), start=1):
            if position > MAX_ROWS + 1:
                raise ValueError(f"Excel input exceeds {MAX_ROWS} data rows.")
            if len(row) > MAX_COLUMNS:
                raise ValueError(f"Excel {sheet_name} row {position} exceeds the column limit.")
            if any(cell.data_type in {"f", "e"} for cell in row):
                raise ValueError(f"Excel {sheet_name} row {position} contains a formula or error cell.")
            if any(cell.value is not None and cell.number_format not in (
                {"General", "@"} if isinstance(cell.value, str) else {"General"}
            ) for cell in row):
                raise ValueError(f"Excel {sheet_name} row {position} requires General or Text cell formatting.")
            yield position, [cell.value for cell in row]
    finally:
        workbook.close()


def _reject_hidden_word_text(document, table):
    stylebook = document.styles
    definitions = {style.style_id: style.element for style in stylebook}
    applied = {item.get(qn("w:val")) for item in table._tbl.xpath(
        "./w:tblPr/w:tblStyle | .//w:pPr/w:pStyle | .//w:rPr/w:rStyle"
    )}
    for kind in (WD_STYLE_TYPE.TABLE, WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER):
        if default := stylebook.default(kind):
            applied.add(default.style_id)
    roots = [table._tbl, *stylebook.element.findall(qn("w:docDefaults"))]
    visited = set()
    while applied:
        style_id = applied.pop()
        if style_id in visited:
            continue
        style = definitions.get(style_id)
        if style is None:
            raise ValueError("Word RCM table references an unknown text or table style.")
        visited.add(style_id)
        roots.append(style)
        parent = style.find(qn("w:basedOn"))
        if parent is not None:
            applied.add(parent.get(qn("w:val")))
    tags = tuple(qn(f"w:{name}") for name in WORD_HIDDEN_FORMATS)
    if any(flag.get(qn("w:val")) not in {"0", "false", "off"}
           for root in roots for flag in root.iter(*tags)):
        raise ValueError("Word RCM table must not contain hidden text formatting.")


def _require_plain_word_table(table):
    allowed_children = {
        "tbl": ("tblPr", "tblGrid", "tr"),
        "tr": ("trPr", "tc"),
        "tc": ("tcPr", "p"),
        "p": ("pPr", "r"),
        "r": ("rPr", "br", "cr", "noBreakHyphen", "t", "tab"),
    }
    for parent, children in allowed_children.items():
        allowed = {qn(f"w:{child}") for child in children}
        for element in table._tbl.iter(qn(f"w:{parent}")):
            if any(child.tag not in allowed for child in element):
                raise ValueError("Word RCM table requires plain text cells without embedded or special content.")
    if table._tbl.xpath(".//w:gridSpan | .//w:vMerge | .//w:hMerge | .//w:gridBefore | .//w:gridAfter"):
        raise ValueError("Word RCM table requires plain text cells without merges or skipped columns.")
    revisions = (
        "ins", "del", "moveFrom", "moveTo", "cellIns", "cellDel", "cellMerge",
        "tblPrChange", "tblPrExChange", "tblGridChange", "trPrChange", "tcPrChange", "pPrChange", "rPrChange",
    )
    if next(table._tbl.iter(*(qn(f"w:{name}") for name in revisions)), None) is not None:
        raise ValueError("Word RCM table must not contain unresolved tracked revisions.")


def _docx(raw):
    with ZipFile(BytesIO(raw)) as package:
        _check_package(package)
    document = Document(BytesIO(raw))
    tables = document.tables
    if len(tables) != 1 or len(document.element.body.xpath(".//w:tbl")) != 1:
        raise ValueError("Word RCM input must contain one top-level table.")
    table = tables[0]
    _require_plain_word_table(table)
    if len(table.columns) > MAX_COLUMNS or len(table.rows) > MAX_ROWS + 1:
        raise ValueError("Word RCM table exceeds the column or row limit.")
    _reject_hidden_word_text(document, table)
    for position, row in enumerate(table.rows, start=1):
        yield position, [cell.text for cell in row.cells]


def _blank(value):
    return value is None or isinstance(value, str) and not value.strip()


def _table(rows, label, required, optional):
    limit = len(required) + len(optional)
    if not rows:
        raise ValueError(f"{label} has no header row.")
    _, raw_headers = rows[0]
    while raw_headers and _blank(raw_headers[-1]):
        raw_headers.pop()
    if len(raw_headers) > limit:
        raise ValueError(f"{label} has more columns than its input contract.")
    headers = [_text(value, label, "header", required=True).casefold() for value in raw_headers]
    if len(headers) != len(set(headers)):
        raise ValueError(f"{label} repeats a column heading.")
    if missing := set(required) - set(headers):
        raise ValueError(f"{label} is missing columns: {', '.join(sorted(missing))}.")
    if extra := set(headers) - set(required + optional):
        raise ValueError(f"{label} has unsupported columns: {', '.join(sorted(extra))}.")
    for position, values in rows[1:]:
        if all(map(_blank, values)):
            continue
        if any(not _blank(value) for value in values[len(headers):]):
            raise ValueError(f"{label} row {position} contains data outside the named columns.")
        yield position, dict(zip(headers, values))


def _text(value, label, field, *, required=False):
    if _blank(value) and not required:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} requires text for {field!r}.")
    return value.strip()


def _list(value, label, field):
    value = _text(value, label, field)
    items = [] if value is None else [part.strip() for part in value.split(";")]
    if any(not part for part in items):
        raise ValueError(f"{label} has an empty value in {field!r}.")
    return items


def _read_table(raw, reader, label, required, optional):
    try:
        rows = list(reader(raw))
    except (BadZipFile, etree.XMLSyntaxError, ParseError, KeyError, TypeError, IndexError, OverflowError) as exc:
        raise ValueError(f"{label} is not a readable Office table.") from exc
    return _table(rows, label, required, optional)


def read_rcm(path: Path):
    raw = _read_bytes(path)
    excel = path.suffix.casefold() == ".xlsx"
    label = "Excel RCM" if excel else "Word RCM"
    reader = (lambda data: _xlsx(data, "RCM")) if excel else _docx
    rows = _read_table(raw, reader, label, RCM_REQUIRED, RCM_OPTIONAL)
    risks, locations = {}, {}
    for position, row in rows:
        at = f"{label} row {position}"
        risk_id, statement, rating, control_id = (_text(row.get(key), at, key, required=True) for key in RCM_REQUIRED)
        if rating not in {"Low", "Medium", "High"}:
            raise ValueError(f"{at} requires inherent risk rating Low, Medium or High.")
        stage1 = {
            "risk_statement": statement,
            "risk_category": _text(row.get("risk category"), at, "risk category"),
            "source_references": _list(row.get("source references"), at, "source references"),
        }
        risk = risks.setdefault(risk_id, {
            "risk_id": risk_id, "stage1": stage1,
            "stage2": {"inherent_risk_rating": rating, "controls": []}, "stage3": {},
        })
        if risk["stage1"] != stage1 or risk["stage2"]["inherent_risk_rating"] != rating:
            raise ValueError(f"{at} disagrees with a previous row for the same risk.")
        occurrence = (risk_id, control_id)
        if occurrence in locations:
            raise ValueError(f"{at} repeats a control within the same risk.")
        control = {"control_id": control_id}
        for key, column in RCM_CONTROL_COLUMNS:
            control[key] = _text(row.get(column), at, column)
        risk["stage2"]["controls"].append(control)
        if reliability := _text(row.get("it control reliability"), at, "it control reliability"):
            risk["stage3"].setdefault("controls_it_assessment", []).append({
                "control_id": control_id, "control_reliability": reliability,
            })
        locations[occurrence] = f"office:xlsx:RCM!row={position}" if excel else f"office:docx:table=1/row={position}"
    return raw, {"rcm_version": "2.0.0", "risks": list(risks.values())}, locations


def _occurrence_facts(rcm):
    facts = {}
    for risk in rcm["risks"]:
        stage1, stage2, stage3 = (risk[stage] for stage in ("stage1", "stage2", "stage3"))
        risk_facts = {
            "risk statement": stage1["risk_statement"],
            "risk category": stage1.get("risk_category"),
            "inherent risk rating": stage2["inherent_risk_rating"],
            "source references": sorted(stage1.get("source_references", [])),
        }
        reliability = {
            assessment["control_id"]: assessment.get("control_reliability")
            for assessment in stage3.get("controls_it_assessment", [])
        }
        for control in stage2["controls"]:
            occurrence = (risk["risk_id"], control["control_id"])
            if occurrence in facts:
                raise ValueError(f"RCM repeats risk/control occurrence {occurrence!r}.")
            facts[occurrence] = {
                **risk_facts,
                **{column: control.get(key) for key, column in RCM_CONTROL_COLUMNS},
                "it control reliability": reliability.get(control["control_id"]),
            }
    return facts


def require_matching_rcm(office_rcm, authoritative_rcm):
    """Require equal Office facts for every occurrence in two validated UC7 RCMs."""
    office_facts = _occurrence_facts(office_rcm)
    authoritative_facts = _occurrence_facts(authoritative_rcm)
    if missing := authoritative_facts.keys() - office_facts.keys():
        raise ValueError(f"Office RCM is missing authoritative risk/control occurrence {min(missing)!r}.")
    if extra := office_facts.keys() - authoritative_facts.keys():
        raise ValueError(f"Office RCM has unexpected risk/control occurrence {min(extra)!r}.")
    for occurrence, fields in office_facts.items():
        for field, value in fields.items():
            if value != authoritative_facts[occurrence][field]:
                raise ValueError(f"Office RCM disagrees with authoritative RCM on {field!r} for {occurrence!r}.")


def read_resources(path: Path):
    raw = _read_bytes(path)
    rows = _read_table(raw, lambda data: _xlsx(data, "Auditors"), "Excel auditors", RESOURCE_REQUIRED, RESOURCE_OPTIONAL)
    auditors = []
    for position, row in rows:
        at = f"Excel Auditors row {position}"
        hours = row.get("available hours")
        try:
            valid_hours = type(hours) in {int, float} and isfinite(hours) and hours >= 0
        except OverflowError:
            valid_hours = False
        if not valid_hours:
            raise ValueError(f"{at} requires a nonnegative numeric value for 'available hours'.")
        auditor = {
            "name": _text(row.get("name"), at, "name", required=True),
            "skills": _list(row.get("skills"), at, "skills"),
            "available_hours": hours,
        }
        if seniority := _text(row.get("seniority"), at, "seniority"):
            auditor["seniority"] = seniority
        auditors.append(auditor)
    return raw, auditors
