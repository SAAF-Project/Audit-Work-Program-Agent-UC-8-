"""Verify the four-tab review workbook from the ordinary offline CLI."""

import json
import math
import sys
from zipfile import ZipFile

import openpyxl
import pytest

from publication import Publication, artifact_paths
from test_native_batch import NativeBatch, provider_row, producer_shaped_overlap
import work_program_generator as wpg


def run_demo(monkeypatch, output, review=False):
    args = ["uc8", "--demo", "--output", str(output)]
    if review:
        args.extend(("--xlsx-layout", "review"))
    monkeypatch.setattr(sys, "argv", args)
    wpg.main()


def resolve_pointer(report, pointer):
    item = report
    for token in pointer[1:].split("/"):
        item = item[int(token)] if isinstance(item, list) else item[token]
    return item


def records(sheet):
    headings, *rows = sheet.values
    return [dict(zip(headings, row)) for row in rows]


@pytest.mark.parametrize("incomplete", [False, True])
def test_review_layout_keeps_source_bound_draft_and_alerts(tmp_path, monkeypatch, incomplete):
    output = tmp_path / "report.json"
    if incomplete:
        demo = wpg.call_demo_batch

        def partial(controls, auditors):
            answers, trace = demo(controls, auditors)
            missing = trace["requests"][0]["custom_id"]
            del answers[missing]
            trace["responses"] = [row for row in trace["responses"] if row["custom_id"] != missing]
            trace["batch_issues"] = ["=1+1"]
            return answers, trace

        monkeypatch.setattr(wpg, "call_demo_batch", partial)
        with pytest.raises(SystemExit, match="incomplete run"):
            run_demo(monkeypatch, output, review=True)
    else:
        run_demo(monkeypatch, output, review=True)

    pinned = Publication(artifact_paths(output)).verified_paths()
    report = json.loads(pinned["json"].read_bytes())
    workbook = openpyxl.load_workbook(pinned["excel"])
    try:
        assert workbook.sheetnames == ["Summary", "Work Program", "Resource Summary", "Quality Alerts"]
        summary = dict(workbook["Summary"].values)
        assert summary["Generation status"] == ("INCOMPLETE" if incomplete else "COMPLETE")
        assert summary["Generation status"] == report["run_status"].upper()
        assert summary["Review status"].startswith("PLANNING DRAFT")
        assert report["review_status"] == "planning_draft"
        assert summary["Publication generation"] == report["publication_generation"]
        assert summary["RCM SHA-256"] == report["input_provenance"]["rcm_sha256"]
        planned = sum("error" not in entry for entry in report["work_program"])
        assert summary["Controls with proposed tests"] == planned
        steps = [step for entry in report["work_program"] if "error" not in entry
                 for step in (entry["test_of_design"], *entry["tests_of_effectiveness"])]
        assert summary["Planned test steps"] == len(steps)
        assert summary["Estimated test hours"] == pytest.approx(sum(step["estimated_hours"] for step in steps))
        assert summary["Available hours"] == pytest.approx(sum(
            person["available_hours"] for person in report["resource_alert"]["resource_summary"]
        ))
        assert summary["Steps with a proposed CAAT"] == sum(
            bool((step.get("caat_tool") or "").strip() and (step.get("caat_pseudocode") or "").strip()) for step in steps
        )

        observed_tasks = []
        for task in records(workbook["Work Program"]):
            pointer = task["Report JSON pointer"]
            entry = resolve_pointer(report, "/".join(pointer.split("/")[:3]))
            assert task["Request ID"] == entry["source"]["request_id"]
            assert task["RCM Path"] == entry["source"]["rcm_pointer"]
            assert task["Risk ID"] == entry["risk_id"] and task["Control ID"] == entry["control_id"]
            item = resolve_pointer(report, pointer)
            if task["Test Type"] == "ERROR":
                assert task["Step"] == item and task["Required Skill"] is None
                assert task["Est. Hours"] is None
            else:
                assert task["Step"] == item["step"]
                assert task["Required Skill"] == item["skill_required"]
                assert task["Proposed CAAT Approach"] == (item.get("caat_pseudocode") or None)
                expected_hours = item["estimated_hours"]
                workbook_hours = task["Est. Hours"]
                assert type(expected_hours) in (int, float)
                assert math.isfinite(expected_hours) and expected_hours >= 0
                assert type(workbook_hours) in (int, float)
                assert math.isfinite(workbook_hours) and workbook_hours >= 0
                assert workbook_hours == pytest.approx(expected_hours), pointer
            observed_tasks.append(pointer)
        expected_tasks = []
        for i, entry in enumerate(report["work_program"]):
            prefix = f"/work_program/{i}"
            if "error" in entry:
                expected_tasks.append(f"{prefix}/error")
            else:
                expected_tasks.append(f"{prefix}/test_of_design")
                expected_tasks.extend(f"{prefix}/tests_of_effectiveness/{j}"
                                      for j in range(len(entry["tests_of_effectiveness"])))
        assert observed_tasks == expected_tasks

        alerts = records(workbook["Quality Alerts"])
        expected_alerts = {f"/batch_issues/{i}" for i in range(len(report["batch_issues"]))}
        expected_alerts |= {f"/resource_alert/alerts/{i}" for i in range(len(report["resource_alert"]["alerts"]))}
        for i, entry in enumerate(report["work_program"]):
            if "error" in entry:
                expected_alerts.add(f"/work_program/{i}/error")
            expected_alerts |= {f"/work_program/{i}/sufficiency_flags/{j}"
                                for j in range(len(entry.get("sufficiency_flags", [])))}
        assert set(row["Report JSON pointer"] for row in alerts) == expected_alerts
        assert summary["Recorded alerts"] == len(alerts) == len(expected_alerts)
        for alert in alerts:
            pointer = alert["Report JSON pointer"]
            actual_value = alert["Signal"] if alert["Category"] == "Test design" else alert["Detail"]
            assert actual_value == resolve_pointer(report, pointer)
            assert alert["Suggested review action"]
            if pointer.startswith("/work_program/"):
                entry = resolve_pointer(report, "/".join(pointer.split("/")[:3]))
                assert alert["Request ID"] == entry["source"]["request_id"]
                assert alert["RCM Path"] == entry["source"]["rcm_pointer"]
        if incomplete:
            assert {row["Signal"] for row in alerts} >= {"Batch issue", "Unprocessed control"}
            assert any(cell.value == "=1+1" and cell.data_type == "s" for cell in workbook["Quality Alerts"]["H"])
        assert not any(cell.data_type == "f" or cell.hyperlink
                       for sheet in workbook for row in sheet for cell in row)
    finally:
        workbook.close()
    with ZipFile(pinned["excel"]) as archive:
        assert not any(name.startswith("xl/externalLinks/") for name in archive.namelist())


def test_existing_layout_and_review_projection_agree_on_existing_task_columns(tmp_path, monkeypatch):
    old, new = tmp_path / "standard.json", tmp_path / "review.json"
    run_demo(monkeypatch, old)
    run_demo(monkeypatch, new, review=True)
    standard = openpyxl.load_workbook(old.with_suffix(".xlsx"))
    review = openpyxl.load_workbook(new.with_suffix(".xlsx"))
    try:
        assert standard.sheetnames == ["Run Status", "Work Program", "Resource Summary"]
        assert list(standard["Resource Summary"].values) == list(review["Resource Summary"].values)
        original_rows = list(standard["Work Program"].values)
        assert original_rows == [row[:len(original_rows[0])] for row in review["Work Program"].values]
    finally:
        standard.close()
        review.close()


def test_review_render_failure_preserves_previous_generation(tmp_path, monkeypatch):
    output = tmp_path / "report.json"
    run_demo(monkeypatch, output)
    publisher = Publication(artifact_paths(output))
    before = publisher.verified_paths()
    hashes = {kind: path.read_bytes() for kind, path in before.items()}

    def failed_render(*args):
        raise ValueError("synthetic quality sheet error")

    monkeypatch.setattr(wpg, "_add_quality_alerts", failed_render)
    with pytest.raises(SystemExit, match="synthetic quality sheet error"):
        run_demo(monkeypatch, output, review=True)
    assert publisher.verified_paths() == before
    assert hashes == {kind: path.read_bytes() for kind, path in before.items()}


def test_review_layout_keeps_shared_control_occurrences_distinct(tmp_path, monkeypatch):
    source = producer_shaped_overlap()
    run = NativeBatch(tmp_path, monkeypatch, source)
    controls = wpg.flatten_rcm(source)
    rows = [provider_row(row["control_id"], custom_id=wpg.request_id(row), risk_id=row["risk_id"])
            for row in reversed(controls)]
    run.run(rows, xlsx_layout="review")
    report = run.report("complete")
    expected = {(entry["risk_id"], entry["source"]["request_id"], entry["source"]["rcm_pointer"])
                for entry in report["work_program"] if entry["control_id"] == "CTRL-0001"}
    workbook = openpyxl.load_workbook(run.output.with_suffix(".xlsx"))
    try:
        rows = records(workbook["Work Program"])
        designs = {(row["Risk ID"], row["Request ID"], row["RCM Path"]) for row in rows
                   if row["Control ID"] == "CTRL-0001" and row["Test Type"] == "Design"}
        assert len(expected) == 2 and designs == expected
    finally:
        workbook.close()


@pytest.mark.parametrize(("sample_size", "tool"), [(9007199254740993, "Mock table query"), (10 ** 29 + 1, "Python/pandas")])
def test_review_layout_keeps_exact_sample_size_and_marks_long_excerpt(tmp_path, monkeypatch, sample_size, tool):
    run = NativeBatch(tmp_path, monkeypatch)
    approach = "a" * 32766 + "😀" + "synthetic tail"

    def large(answer):
        step = answer["tests_of_effectiveness"][0]
        step["sampling_approach"]["sample_size"] = sample_size
        step["caat_pseudocode"] = approach
        step["caat_tool"] = tool

    run.run([provider_row("C-1", mutate=large), provider_row("C-2")], xlsx_layout="review")
    report = run.report("complete")
    workbook = openpyxl.load_workbook(run.output.with_suffix(".xlsx"))
    try:
        sheet = workbook["Work Program"]
        rendered = records(sheet)
        row_index, target = next((index, row) for index, row in enumerate(rendered, 2)
                                 if row["Control ID"] == "C-1" and row["Test Type"] == "Effectiveness 1")
        original = resolve_pointer(report, target["Report JSON pointer"])
        assert original["sampling_approach"]["sample_size"] == sample_size
        assert target["Sample Size"] == str(sample_size)
        excerpt = target["Proposed CAAT Approach"]
        assert excerpt.endswith(" [Full text in report JSON]")
        assert len(excerpt.encode("utf-16-le")) // 2 <= 32767
        assert original["caat_pseudocode"] == approach
        assert any(cell.value == "Design" and cell.fill.fgColor.rgb.endswith("DCE9F9") for cell in sheet["H"])
        assert sheet[f"H{row_index}"].fill.fgColor.rgb.endswith("E8E0F5")
        proposed = sum(bool((row["CAAT Tool"] or "").strip() and (row["Proposed CAAT Approach"] or "").strip())
                       for row in rendered)
        assert dict(workbook["Summary"].values)["Steps with a proposed CAAT"] == proposed
    finally:
        workbook.close()
