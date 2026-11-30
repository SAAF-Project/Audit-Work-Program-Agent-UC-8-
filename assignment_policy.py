"""Deterministic UC8 auditor assignment and resource checks (standard library only)."""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import Optional


POLICY_FORMAT = "saaf.uc8.assignment-policy/v1"
ASSIGNMENT_POLICY_GAP = "ASSIGNMENT_POLICY_GAP"
SENIORITY_RANK = {"junior": 1, "senior": 2, "manager": 3, "specialist": 3}
METHODOLOGIES = {
    "analytical": "analytical",
    "analytical procedure": "analytical",
    "re-performance": "re-performance",
    "inspection": "inspection",
    "inquiry": "inquiry",
    "observation": "observation",
}
RISK_RATINGS = {"low", "medium", "high"}


@dataclass(frozen=True)
class AssignmentRule:
    minimum_seniority: str
    one_of_skills: tuple[str, ...] = ()


@dataclass(frozen=True)
class AssignmentPolicy:
    default_rule: AssignmentRule
    rules: dict[tuple[str, str], AssignmentRule]
    minimum_utilisation_percent: Optional[int] = None


def _normalise(value) -> str:
    return value.strip().casefold() if isinstance(value, str) else ""


def _object_fields(value, required, optional, label) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected an object")
    if missing := required - value.keys():
        raise ValueError(f"{label}: missing {', '.join(sorted(missing))}")
    if unexpected := value.keys() - required - optional:
        raise ValueError(f"{label}: unexpected fields {', '.join(sorted(unexpected))}")


def _seniority(value, label) -> str:
    level = _normalise(value)
    if level not in SENIORITY_RANK:
        raise ValueError(f"{label}: expected junior, senior, manager or specialist")
    return level


def parse_policy(decoded_json) -> AssignmentPolicy:
    """Validate a decoded policy; reject duplicate methodology/risk rules after normalisation."""
    label = "Assignment policy"
    _object_fields(decoded_json, {"format", "default_minimum_seniority", "rules"}, {"minimum_utilisation_percent"}, label)
    if decoded_json["format"] != POLICY_FORMAT:
        raise ValueError(f"{label}/format: expected {POLICY_FORMAT!r}")
    default = AssignmentRule(_seniority(decoded_json["default_minimum_seniority"], f"{label}/default_minimum_seniority"))
    threshold = decoded_json.get("minimum_utilisation_percent")
    if "minimum_utilisation_percent" in decoded_json and (type(threshold) is not int or not 0 <= threshold <= 100):
        raise ValueError(f"{label}/minimum_utilisation_percent: expected an integer from 0 to 100")
    if not isinstance(decoded_json["rules"], list):
        raise ValueError(f"{label}/rules: expected an array")
    rules = {}
    for index, value in enumerate(decoded_json["rules"]):
        path = f"{label}/rules/{index}"
        _object_fields(value, {"methodology", "risk_rating", "minimum_seniority"}, {"one_of_skills"}, path)
        methodology = METHODOLOGIES.get(_normalise(value["methodology"]))
        if methodology is None:
            raise ValueError(f"{path}/methodology: expected one recognised methodology")
        rating = _normalise(value["risk_rating"])
        if rating not in RISK_RATINGS:
            raise ValueError(f"{path}/risk_rating: expected low, medium or high")
        if (methodology, rating) in rules:
            raise ValueError(f"{path}: duplicate methodology and risk rating {methodology!r}, {rating!r}")
        skill_values = value.get("one_of_skills", [])
        if not isinstance(skill_values, list) or not all(_normalise(skill) for skill in skill_values):
            raise ValueError(f"{path}/one_of_skills: expected an array of nonblank skill tags")
        rules[methodology, rating] = AssignmentRule(
            _seniority(value["minimum_seniority"], f"{path}/minimum_seniority"),
            tuple(dict.fromkeys(_normalise(skill) for skill in skill_values)),
        )
    return AssignmentPolicy(default, rules, threshold)


def validate_roster(auditors: list[dict], policy: Optional[AssignmentPolicy]) -> None:
    """Require usable seniority on the validated resource directory when policy is enabled."""
    if policy is not None:
        for index, auditor in enumerate(auditors):
            _seniority(auditor.get("seniority"), f"Resources/{index}/seniority")


def _rule_for_step(entry: dict, step: dict, policy: AssignmentPolicy) -> tuple[Optional[AssignmentRule], str]:
    method = step.get("methodology")
    methodology = METHODOLOGIES.get(_normalise(method))
    if methodology is None:
        return None, f"methodology {method!r} is unknown or compound"
    rating = entry.get("significance")
    risk_rating = _normalise(rating)
    if risk_rating not in RISK_RATINGS:
        return None, f"inherent risk rating {rating!r} is unknown"
    return policy.rules.get((methodology, risk_rating), policy.default_rule), ""


def _no_match_reason(step: dict, rule: AssignmentRule) -> str:
    criteria = f"required skill {step['skill_required']!r} and minimum seniority {rule.minimum_seniority}"
    if rule.one_of_skills:
        criteria += f" and at least one of {', '.join(rule.one_of_skills)}"
    return f"no auditor meets {criteria}"


def _steps(entry: dict) -> list[dict]:
    return [entry["test_of_design"], *entry["tests_of_effectiveness"]]


def allocate(work_program: list[dict], auditors: list[dict], policy: Optional[AssignmentPolicy] = None) -> list[str]:
    """Mutate assignments in task order and return reasons for any policy gaps."""
    validate_roster(auditors, policy)
    remaining = {auditor["name"]: Decimal(str(auditor["available_hours"])) for auditor in auditors}
    skills_by_name = {
        auditor["name"]: {_normalise(skill) for skill in auditor["skills"]}
        for auditor in auditors
    }
    ranks = {auditor["name"]: SENIORITY_RANK[_normalise(auditor["seniority"])] for auditor in auditors} if policy else {}
    alerts = []
    for entry in work_program:
        if "error" in entry:
            continue
        alert_count = len(alerts)
        for index, step in enumerate(_steps(entry)):
            skill = _normalise(step["skill_required"])
            matching = [name for name, skills in skills_by_name.items() if skill in skills]
            if policy is not None:
                rule, reason = _rule_for_step(entry, step, policy)
                if rule is None:
                    matching = []
                else:
                    min_rank = SENIORITY_RANK[rule.minimum_seniority]
                    matching = [
                        name for name in matching if ranks[name] >= min_rank
                        and (not rule.one_of_skills or skills_by_name[name].intersection(rule.one_of_skills))
                    ]
                    if not matching:
                        reason = _no_match_reason(step, rule)
                if reason:
                    phase = "Test of design" if index == 0 else f"Test of effectiveness {index}"
                    alerts.append(f"{entry.get('risk_id', 'unknown risk')}/{entry['control_id']} — {phase} unassigned: {reason}.")
            # max preserves resource-directory order on a tie. As before, an
            # eligible auditor can exceed capacity and be flagged for review.
            chosen = max(matching, key=remaining.__getitem__, default=None)
            step["assigned_to"] = chosen
            if chosen is not None:
                remaining[chosen] -= Decimal(str(step["estimated_hours"]))
        if policy is not None:
            flags = entry.get("sufficiency_flags", [])
            if len(alerts) > alert_count and ASSIGNMENT_POLICY_GAP not in flags:
                entry.setdefault("sufficiency_flags", []).append(ASSIGNMENT_POLICY_GAP)
            elif len(alerts) == alert_count and ASSIGNMENT_POLICY_GAP in flags:
                flags.remove(ASSIGNMENT_POLICY_GAP)
    return alerts


def _assigned_hours(entry: dict):
    if "error" not in entry:
        for step in _steps(entry):
            if step["assigned_to"] is not None:
                yield step["assigned_to"], str(step["estimated_hours"])


def calculate_hours(entry: dict) -> dict[str, Decimal]:
    """Return decimal totals for the assigned steps in one entry."""
    totals: dict[str, Decimal] = {}
    for name, hours in _assigned_hours(entry):
        totals[name] = totals.get(name, Decimal(0)) + Decimal(hours)
    return totals


def check_resource_totals(work_program: list[dict], auditors: list[dict], policy: Optional[AssignmentPolicy] = None) -> dict:
    """Aggregate assignments and optionally check the exact utilisation threshold."""
    threshold = policy.minimum_utilisation_percent if policy is not None else None
    aggregated: dict[str, Decimal] = {}
    exact: dict[str, Fraction] = {}
    for entry in work_program:
        for name, hours in calculate_hours(entry).items():
            aggregated[name] = aggregated.get(name, Decimal(0)) + hours
        if threshold is not None:
            for name, hours in _assigned_hours(entry):
                exact[name] = exact.get(name, Fraction(0)) + Fraction(hours)
    alerts = []
    summary = []
    for auditor in auditors:
        name = auditor["name"]
        assigned = aggregated.get(name, Decimal(0))
        available = Decimal(str(auditor["available_hours"]))
        delta = assigned - available
        status = "OK"
        if delta > 0:
            status = "OVERRUN"
            alerts.append(f"{name}: {assigned}h assigned vs {available}h available (+{delta}h overrun)")
        elif threshold is not None and available > 0 and exact.get(name, Fraction(0)) * 100 < Fraction(available) * threshold:
            status = "UNDERUTILISED"
            alerts.append(f"{name}: assigned hours are below {threshold}% of available hours (advisory)")
        summary.append({
            "auditor": name,
            "assigned_hours": float(assigned),
            "available_hours": auditor["available_hours"],
            "status": status,
            "delta": float(delta),
        })
    return {"resource_summary": summary, "alerts": alerts}
