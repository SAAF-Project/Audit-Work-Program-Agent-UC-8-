"""Offline tests use synthetic data and must never talk to a provider."""

import sys
from pathlib import Path

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def offline_provider(monkeypatch):
    import work_program_generator as wpg

    def fail(*args, **kwargs):
        pytest.fail("A synthetic test attempted to construct a live provider client")

    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(wpg, "load_dotenv", lambda: None)
    monkeypatch.setattr(wpg.anthropic, "Anthropic", fail)
    monkeypatch.setattr(wpg, "AUDIT_SCOPE_PERIOD", "Jan-Dec 2025")
