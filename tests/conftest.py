"""Offline test setup: no API key, no network, no model call.

``work_program_generator`` refuses to import without ANTHROPIC_API_KEY, so tests set a placeholder value. It is never
sent anywhere: every test replaces ``call_claude_batch`` (the only function that talks to the API) with a stub.
"""
import os
import sys
from pathlib import Path

os.environ["ANTHROPIC_API_KEY"] = "test-placeholder-not-a-real-key"
os.environ["AUDIT_SCOPE_PERIOD"] = "Jan-Dec 2025"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
