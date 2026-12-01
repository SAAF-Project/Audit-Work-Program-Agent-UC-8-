"""Synthetic assignment policy tests; provider replay uses only mock HTTP."""

from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
import json
import sys

from docx import Document
import openpyxl
import pytest
from jsonschema.exceptions import ValidationError

import assignment_policy as ap
import contracts
import work_program_generator as wpg
from test_contracts import DEMO, load_json
from test_followups import make_rcm
from test_native_batch import NativeBatch, provider_row
from test_office_input import AUDITOR_COLUMNS, xlsx

SAMPLE = DEMO / "assignment-policy.json"


def policy_data(**fields):
    return {"format": ap.POLICY_FORMAT, "default_minimum_seniority": "junior", "rules": []} | fields


def auditor(name, seniority, skills, hours):
    return {"name": name, "seniority": seniority, "skills": skills, "available_hours": hours}


def step(methodology="Inspection", skill="Exact skill", hours=1):
    return {"methodology": methodology, "skill_required": skill, "estimated_hours": hours, "assigned_to": "Prior"}


def entry(design, *effectiveness, rating="High"):
    return {"risk_id": "R-1", "control_id": "C-1", "significance": rating,
            "test_of_design": design, "tests_of_effectiveness": list(effectiveness), "sufficiency_flags": []}


RULE = {"methodology": "Analytical", "risk_rating": "High", "minimum_seniority": "Senior", "one_of_skills": ["SQL"]}


@pytest.mark.parametrize("data, message", [
    ({"format": ap.POLICY_FORMAT, "rules": []}, "missing default_minimum_seniority"),
    ({"format": ap.POLICY_FORMAT, "default_minimum_seniority": "junior"}, "missing rules"),
    (policy_data(format="v2"), "/format"),
    (policy_data(default_minimum_seniority="lead"), "/default_minimum_seniority"),
    (policy_data(rules=None), "/rules: expected an array"),
    (policy_data(rules=[RULE, RULE | {"methodology": " Analytical Procedure ", "risk_rating": " high "}]), "duplicate methodology"),
    (policy_data(rules=[RULE | {"methodology": "Inquiry and Inspection"}]), "/methodology"),
    (policy_data(rules=[RULE | {"risk_rating": "Key"}]), "/risk_rating"),
    (policy_data(rules=[RULE | {"minimum_seniority": "missing"}]), "/minimum_seniority"),
    (policy_data(rules=[RULE | {"one_of_skills": "SQL"}]), "/one_of_skills"),
    (policy_data(rules=[RULE | {"one_of_skills": ["  "]}]), "/one_of_skills"),
    (policy_data(rules=[RULE | {"supervisor_override": True}]), "unexpected fields supervisor_override"),
    *((policy_data(minimum_utilisation_percent=value), "/minimum_utilisation_percent")
      for value in (True, None, -1, 101, 50.0, "50")),
])
def test_policy_rejects_invalid_fields(data, message):
    with pytest.raises(ValueError, match=message):
        ap.parse_policy(data)


def test_exact_required_skill_minimum_seniority_and_one_of_additional_skills():
    policy = ap.parse_policy(policy_data(rules=[RULE]))
    roster = [
        auditor("Junior", " junior ", ["Exact skill", "SQL"], 100),
        auditor("Adjacent skill", "specialist", ["Exact skill advanced", "SQL"], 100),
        auditor("Missing additional skill", "manager", ["Exact skill", "SQL Server"], 100),
        auditor("Senior", "senior", [" EXACT SKILL ", "sql"], 2),
        auditor("Specialist", "specialist", ["exact skill", "SQL"], 2),
    ]
    design, execution, repeat = (step(method) for method in ("Analytical", "Analytical Procedure", "ANALYTICAL"))
    plan = entry(design, execution, repeat)
    assert ap.allocate([plan], roster, policy) == []
    assert [test["assigned_to"] for test in (design, execution, repeat)] == ["Senior", "Specialist", "Senior"]


def test_gap_alerts_identify_unknown_compound_and_ineligible_steps():
    policy = ap.parse_policy(policy_data(default_minimum_seniority="manager"))
    roster = [auditor("Senior", "senior", ["Exact skill"], 5)]
    design, unknown, compound = step(), step("Discussion"), step("Inquiry + Inspection")
    plan = entry(design, unknown, compound)
    plan["sufficiency_flags"] = ["INDEPENDENCE_GAP"]
    gaps = ap.allocate([plan], roster, policy)
    assert [test["assigned_to"] for test in (design, unknown, compound)] == [None] * 3
    assert plan["sufficiency_flags"] == ["INDEPENDENCE_GAP", ap.ASSIGNMENT_POLICY_GAP]
    assert all("R-1/C-1" in gap for gap in gaps)
    assert "Test of design" in gaps[0] and "minimum seniority manager" in gaps[0]
    assert "Test of effectiveness 1" in gaps[1] and "Discussion" in gaps[1]
    assert "Test of effectiveness 2" in gaps[2] and "Inquiry + Inspection" in gaps[2]
    assert ap.allocate([plan], roster, policy) == gaps
    assert plan["sufficiency_flags"].count(ap.ASSIGNMENT_POLICY_GAP) == 1
    unknown["methodology"] = compound["methodology"] = "Inspection"
    roster[0]["seniority"] = "specialist"
    assert ap.allocate([plan], roster, policy) == []
    assert plan["sufficiency_flags"] == ["INDEPENDENCE_GAP"]


def test_recognised_unlisted_pair_uses_default_and_capacity_remains_advisory():
    policy = ap.parse_policy(policy_data(default_minimum_seniority="manager", rules=[RULE]))
    roster = [auditor("Manager", "manager", ["Exact skill"], 0), auditor("Specialist", "specialist", ["Exact skill"], 0)]
    design, execution = step("Observation"), step("Analytical")
    plan = entry(design, execution, rating="Low")
    assert ap.allocate([plan], roster, policy) == []
    assert (design["assigned_to"], execution["assigned_to"]) == ("Manager", "Specialist")
    assert [row["status"] for row in ap.check_resource_totals([plan], roster, policy)["resource_summary"]] == ["OVERRUN"] * 2
    assert ap.calculate_hours(plan) == {"Manager": Decimal(1), "Specialist": Decimal(1)}


def test_underutilisation_only_checks_explicit_threshold_with_positive_availability():
    roster = [auditor("Exact", "junior", ["Exact skill"], 0.6), auditor("Below", "senior", ["Exact skill"], 1),
              auditor("Zero", "manager", [], 0), auditor("Standby", "manager", [], 2)]
    design, execution, near = step(hours=0.1), step(hours=0.2), step(hours=Decimal("0.49999999999999999999999999999"))
    design["assigned_to"] = execution["assigned_to"] = "Exact"
    near["assigned_to"] = "Below"
    program = [entry(design, execution, near)]
    threshold = ap.parse_policy(policy_data(minimum_utilisation_percent=50))
    result = ap.check_resource_totals(program, roster, threshold)
    assert [row["status"] for row in result["resource_summary"]] == ["OK", "UNDERUTILISED", "OK", "UNDERUTILISED"]
    assert all("(advisory)" in warning for warning in result["alerts"])
    for policy in (None, ap.parse_policy(policy_data()), ap.parse_policy(policy_data(minimum_utilisation_percent=0))):
        assert ap.check_resource_totals(program, roster, policy)["alerts"] == []


def test_legacy_allocation_keeps_exact_skill_tie_break_unknown_method_and_overrun():
    roster = [{"name": name, "skills": [" exact skill "], "available_hours": 1} for name in ("First", "Second")]
    roster[0]["seniority"] = "irrelevant with no policy"
    design, execution, missing = step("Inquiry + Inspection", hours=2), step("Unknown", hours=2), step(skill="Exact")
    plan = entry(design, execution, missing)
    assert wpg.distribute_assignments([plan], roster) is None
    assert [test["assigned_to"] for test in (design, execution, missing)] == ["First", "Second", None]
    assert plan["sufficiency_flags"] == []
    assert [row["status"] for row in wpg.check_resource_totals([plan], roster)["resource_summary"]] == ["OVERRUN"] * 2


def test_opt_in_demo_exposes_exact_policy_digest_in_every_human_report(tmp_path, monkeypatch):
    output = tmp_path / "policy-demo.json"
    monkeypatch.setattr(wpg, "load_dotenv", lambda: pytest.fail("demo must skip dotenv"))
    monkeypatch.setattr(wpg, "provider_batches", lambda: pytest.fail("demo must skip provider config"))
    argv = ["uc8", "--output", str(output)]
    monkeypatch.setattr(sys, "argv", argv + ["--demo", "--assignment-policy", str(SAMPLE), "--xlsx-layout", "review"])
    wpg.main()
    report = load_json(output)
    contracts.validate_work_program(report)
    digest = sha256(SAMPLE.read_bytes()).hexdigest()
    assert report["input_provenance"]["assignment_policy_sha256"] == digest
    assert load_json(tmp_path / "policy-demo_log.json")["input_provenance"] == report["input_provenance"]
    assert [row["status"] for row in report["resource_alert"]["resource_summary"]] == ["OVERRUN", "UNDERUTILISED", "UNDERUTILISED"]
    assert digest in output.with_suffix(".md").read_text(encoding="utf-8")
    workbook = openpyxl.load_workbook(output.with_suffix(".xlsx"))
    assert dict(workbook["Summary"].values)["Assignment policy SHA-256"] == digest
    assert workbook["Resource Summary"]["D3"].value == "UNDERUTILISED"
    assert "(advisory)" in " ".join(str(row[7]) for row in workbook["Quality Alerts"].values)
    workbook.close()
    word = tmp_path / "policy-demo.docx"
    monkeypatch.setattr(sys, "argv", argv + ["--export-word", str(word)])
    wpg.main()
    assert f"Assignment policy SHA-256 {digest}" in [p.text for p in Document(word).paragraphs]

    drifted = deepcopy(report)
    drifted["run_log"]["input_provenance"]["assignment_policy_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="trace input_provenance"):
        contracts.validate_work_program(drifted)
    for field in (report["input_provenance"], report["run_log"]["input_provenance"]):
        field["assignment_policy_sha256"] = "invalid"
    with pytest.raises(ValidationError):
        contracts.WORK_PROGRAM.validate(report)


def test_in_process_policy_assignment_and_provenance_use_the_same_source_bytes(monkeypatch):
    rcm = load_json(DEMO / "rcm.json")
    roster = load_json(DEMO / "assignment-policy-resources.json")
    policy_bytes = (json.dumps(policy_data(default_minimum_seniority="manager"), indent=2) + "\n").encode("utf-8")
    supplied = contracts.canonical_fingerprints(rcm, roster)
    sample_digest = sha256(SAMPLE.read_bytes()).hexdigest()
    forged = dict(supplied, assignment_policy_sha256=sample_digest)
    monkeypatch.setattr(wpg, "provider_batches", lambda: pytest.fail("inconsistent provenance must stop before provider config"))
    with pytest.raises(ValueError, match="SHA-256 disagrees"):
        wpg.generate_work_program(rcm, roster, assignment_policy_bytes=policy_bytes, input_provenance=forged)
    with pytest.raises(ValueError, match="SHA-256 requires the original policy JSON bytes"):
        wpg.generate_work_program(rcm, roster, input_provenance=forged)
    with pytest.raises(ValueError, match="requires the original JSON bytes"):
        wpg.generate_work_program(rcm, roster, assignment_policy_bytes=ap.parse_policy(policy_data()))

    report = wpg.generate_work_program(rcm, roster, mode="demo", assignment_policy_bytes=policy_bytes, input_provenance=supplied)
    digest = sha256(policy_bytes).hexdigest()
    assert digest != sample_digest
    assert report["input_provenance"] == report["run_log"]["input_provenance"] == dict(supplied, assignment_policy_sha256=digest)
    assert "assignment_policy_sha256" not in supplied
    assert all(ap.ASSIGNMENT_POLICY_GAP in row["sufficiency_flags"] for row in report["work_program"])
    assert all(row["test_of_design"]["assigned_to"] is None for row in report["work_program"])

    matching = dict(supplied, assignment_policy_sha256=digest)
    report = wpg.generate_work_program(rcm, roster, mode="demo", assignment_policy_bytes=policy_bytes, input_provenance=matching)
    matching["assignment_policy_sha256"] = sample_digest
    assert report["input_provenance"]["assignment_policy_sha256"] == digest


@pytest.mark.parametrize("case, message", [
    ("invalid JSON", "duplicate JSON key"), ("missing seniority", "Resources/0/seniority"),
    ("unknown seniority", "Resources/0/seniority"), ("collision", "would overwrite an input"),
])
def test_invalid_policy_roster_and_input_collisions_stop_before_provider_config(tmp_path, monkeypatch, case, message):
    roster = [auditor("Senior", "senior", ["analysis"], 10)]
    if case == "missing seniority":
        del roster[0]["seniority"]
    if case == "unknown seniority":
        roster[0]["seniority"] = "lead"
    run = NativeBatch(tmp_path, monkeypatch, make_rcm("C-1"), roster)
    monkeypatch.setattr(wpg, "load_dotenv", lambda: pytest.fail("invalid inputs must stop before dotenv"))
    monkeypatch.setattr(wpg, "provider_batches", lambda: pytest.fail("invalid inputs must stop before provider config"))
    path = run.output if case == "collision" else tmp_path / "policy.json"
    text = json.dumps(policy_data()) if case != "invalid JSON" else '{"format": "a", "format": "b"}'
    path.write_text(text, encoding="utf-8")
    with pytest.raises(SystemExit, match=message):
        run.run(assignment_policy=path)
    assert path.read_text(encoding="utf-8") == text
    assert not run.checkpoint.exists()
    assert not run.output.with_suffix(".md").exists()
    assert not run.calls


def test_provider_resume_requires_unchanged_policy_and_anchors_risk_to_rcm(tmp_path, monkeypatch):
    rcm = make_rcm("C-1", "C-2", rating="High")
    run = NativeBatch(tmp_path, monkeypatch, rcm)
    run.resources = tmp_path / "resources.xlsx"
    xlsx(run.resources, "Auditors", AUDITOR_COLUMNS, [
        ("Junior with extra skill", "analysis; CISA", 20, "junior"),
        ("Senior with required skill", "analysis", 1, "senior"),
    ])
    path = tmp_path / "policy.json"
    payload = SAMPLE.read_bytes()
    path.write_bytes(payload)

    def model_tries_lower_risk(answer):
        answer["significance"] = "Low"

    first, second = provider_row("C-1", mutate=model_tries_lower_risk), provider_row("C-2")
    with pytest.raises(SystemExit, match="Failed requests: C-2"):
        run.run([first], assignment_policy=path)
    report = run.report("incomplete")
    planned = report["work_program"][0]
    assert planned["significance"] == "High"
    assert planned["test_of_design"]["assigned_to"] == "Senior with required skill"
    assert planned["tests_of_effectiveness"][0]["assigned_to"] is None
    assert ap.ASSIGNMENT_POLICY_GAP in planned["sufficiency_flags"]
    gap = "Test of effectiveness 1 unassigned: no auditor meets required skill 'analysis' and minimum seniority senior and at least one of it audit, cisa."
    standby = "Junior with extra skill: assigned hours are below 50% of available hours (advisory)"
    assert report["resource_alert"]["alerts"] == [
        standby,
        "Senior with required skill: 2h assigned vs 1h available (+1h overrun)",
        f"R-1/C-1 — {gap}",
    ]
    digest = sha256(payload).hexdigest()
    assert run.state["input_provenance"]["assignment_policy_sha256"] == digest
    assert run.state["input_provenance"]["resources_sha256"] == sha256(run.resources.read_bytes()).hexdigest()
    assert "saaf.uc8.assignment-policy" not in json.dumps(run.sent)

    calls = run.calls[:]
    with pytest.raises(SystemExit, match="differ from the checkpoint"):
        run.run([first, second], resume=True)
    path.write_bytes(payload + b"\n")
    with pytest.raises(SystemExit, match="differ from the checkpoint"):
        run.run([first, second], resume=True, assignment_policy=path)
    assert run.calls == calls
    path.write_bytes(payload)
    run.run([first, second], resume=True, assignment_policy=path)
    assert run.state["status"] == "complete"
    complete = run.report("complete")
    assert complete["input_provenance"]["assignment_policy_sha256"] == digest
    assert complete["resource_alert"]["alerts"] == [
        standby,
        "Senior with required skill: 4h assigned vs 1h available (+3h overrun)",
        f"R-1/C-1 — {gap}",
        f"R-1/C-2 — {gap}",
    ]
    assert [method for method, _ in run.calls].count("POST") == 1
