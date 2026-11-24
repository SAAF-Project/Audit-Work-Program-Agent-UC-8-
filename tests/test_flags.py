"""Tests for the INQUIRY_ONLY (CO-2.2) and PERIOD_INCOMPLETE (CO-3.4) flags on free-text model output.

Both flags compare text the model wrote ("Inspection and inquiry", "during Jan 1 - Dec 31, 2025"), so they are
heuristics. These tests pin down what they accept and what they flag. All data is synthetic; nothing uses the network.
Run from the repository root: ``python -m pytest tests``.
"""
import pytest

import work_program_generator as wpg

SCOPE = "Jan-Dec 2025"


def step(methodology="Re-performance", population="All invoices in the ERP system during 2025"):
    return {"methodology": methodology, "population": population, "evidence": "Invoice and approval log",
            "sampling_approach": {"method": "random", "sample_size": 30, "rationale": "n/a"}}


def flags(steps, significance="High"):
    return wpg.sufficiency_check({"tests_of_effectiveness": steps}, significance)["sufficiency_flags"]


# --- INQUIRY_ONLY -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("methodology", [
    "inquiry", "Inquiry", " INQUIRY ", "Inquiry of the control owner", "Inquiries with management",
    "Interview with the process owner", "Enquiry of the finance team", "Inquiry only",
])
def test_these_methodologies_are_inquiry_only(methodology):
    assert wpg.is_inquiry_only(methodology)


@pytest.mark.parametrize("methodology", [
    "Inspection and inquiry", "Inspection, inquiry, and re-performance of IPE validation",
    "Inquiry corroborated by observation", "Inquiry and walkthrough", "Inquiry with confirmation from the bank",
    "Re-performance", "Analytical procedure / re-performance (CAAT)", "Reperformance and inquiry",
    "Inquiry and recalculation", "", None, 42,
])
def test_these_methodologies_are_not_inquiry_only(methodology):
    assert not wpg.is_inquiry_only(methodology)


def test_inquiry_only_phrases_raise_the_flag_for_high_and_key():
    steps = [step("Inquiry of the control owner"), step("Interview with the process owner")]
    assert "INQUIRY_ONLY" in flags(steps, "High")
    assert "INQUIRY_ONLY" in flags(steps, "Key")


def test_one_step_with_another_method_clears_the_flag():
    steps = [step("Inquiry of the control owner"), step("Inspection and inquiry")]
    assert "INQUIRY_ONLY" not in flags(steps)


def test_inquiry_only_phrases_are_not_flagged_for_medium_significance():
    assert "INQUIRY_ONLY" not in flags([step("Inquiry of the control owner")], "Medium")


# --- PERIOD_INCOMPLETE --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("population", [
    "All journal entries posted during 2025",
    "All journal entries posted during Jan 1 – Dec 31, 2025",
    "All entries between January 1, 2025 and December 31, 2025",
    "All monthly reviews performed in Jan-Dec 2025",
    "Population for FY2025 extracted from the ERP system",
    "All 12 monthly executions of the close analytics in 2025, sourced from the controller's close calendar",
    "Entries that may be posted in 2025",  # lower-case "may" is a verb, not the month
])
def test_full_year_populations_are_not_flagged(population):
    assert not wpg.period_not_covered(population, SCOPE)


@pytest.mark.parametrize("population", [
    "All journal entries posted during 2024",          # wrong year
    "All journal entries posted in the ERP system",    # no period at all
    "All journal entries posted during Jan-Jun 2025",  # first half only
    "All journal entries posted during Jul-Dec 2025",  # second half only
    "All journal entries posted during Oct-Dec 2025",
    "Entries posted in May 2025",
    "",
    None,
])
def test_populations_that_do_not_cover_the_year_are_flagged(population):
    assert wpg.period_not_covered(population, SCOPE)


def test_a_point_in_time_population_is_flagged_conservatively():
    # "As at 31 December 2025" names a month but not the start of the period: the heuristic cannot tell a
    # snapshot from a short period, so it flags it for the auditor to judge.
    assert wpg.period_not_covered("All privileged accounts as at 31 December 2025", SCOPE)


def test_a_scope_period_over_two_years_needs_both_years():
    scope = "Jul 2024 - Jun 2025"
    assert not wpg.period_not_covered("All entries from Jul 2024 to Jun 2025", scope)
    assert wpg.period_not_covered("All entries posted during 2025", scope)


def test_a_scope_period_without_a_year_keeps_the_old_text_test():
    assert not wpg.period_not_covered("All entries through Q3", "Q1-Q3")
    assert wpg.period_not_covered("All entries in Q1 only", "Q1-Q3")


def test_the_flag_follows_the_scope_period_setting(monkeypatch):
    monkeypatch.setattr(wpg, "AUDIT_SCOPE_PERIOD", "Jan-Dec 2026")
    assert "PERIOD_INCOMPLETE" in flags([step(population="All invoices in the ERP system during 2025")])
    assert "PERIOD_INCOMPLETE" not in flags([step(population="All invoices in the ERP system during 2026")])


def test_sufficiency_check_flags_a_half_year_step_and_not_a_full_year_step(monkeypatch):
    monkeypatch.setattr(wpg, "AUDIT_SCOPE_PERIOD", SCOPE)
    full = step(population="All invoices in the ERP system during Jan 1 - Dec 31, 2025")
    half = step(population="All invoices in the ERP system during Jan-Jun 2025")
    assert "PERIOD_INCOMPLETE" not in flags([full, full])
    assert "PERIOD_INCOMPLETE" in flags([full, half])
