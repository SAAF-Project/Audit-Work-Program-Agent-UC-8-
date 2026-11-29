"""The model's answer is the text block, wherever it sits: newer models can put a thinking block first.

Stubbed batch client, synthetic data, no network. Run from the repository root: ``python -m pytest tests``.
"""
import json
from types import SimpleNamespace

import pytest

import work_program_generator as wpg
from test_followups import AUDITORS, make_rcm, model_entry


def block(kind, text=None):
    return SimpleNamespace(type=kind, text=text) if kind == "text" else SimpleNamespace(type=kind, thinking="internal notes")


def message(*blocks, stop_reason="end_turn"):
    return SimpleNamespace(content=list(blocks), stop_reason=stop_reason, usage=SimpleNamespace(input_tokens=10, output_tokens=20))


def batch_result(control_id, msg):
    return SimpleNamespace(custom_id=control_id, result=SimpleNamespace(type="succeeded", message=msg))


class FakeBatches:
    source = "synthetic"

    def __init__(self, results):
        self._results = results
        self.created = []

    def create(self, requests):
        self.created = requests
        return SimpleNamespace(id="batch_synthetic", processing_status="ended")

    def results(self, batch, batch_id):
        return iter(self._results)


def use_batch(monkeypatch, results):
    monkeypatch.setattr(wpg, "provider_batches", lambda: FakeBatches(results))


# --- _answer_text --------------------------------------------------------------------------------------------------

def test_the_answer_is_the_text_block_even_after_a_thinking_block():
    assert wpg._answer_text(message(block("thinking"), block("text", '{"a": 1}'))) == '{"a": 1}'


def test_a_plain_text_answer_is_returned_as_it_is():
    assert wpg._answer_text(message(block("text", "plain"))) == "plain"


def test_several_text_blocks_are_joined():
    assert wpg._answer_text(message(block("text", '{"a":'), block("text", " 1}"))) == '{"a": 1}'


@pytest.mark.parametrize("blocks", [[], [block("thinking")], [block("redacted_thinking")]])
def test_an_answer_without_a_text_block_gives_none(blocks):
    assert wpg._answer_text(message(*blocks)) is None


# --- call_claude_batch ---------------------------------------------------------------------------------------------

def test_a_thinking_first_answer_is_parsed_and_an_answer_without_text_is_an_error_not_a_crash(monkeypatch):
    controls = wpg.flatten_rcm(make_rcm("C-1", "C-2"))
    use_batch(monkeypatch, [
        batch_result("C-1", message(block("thinking"), block("text", json.dumps(model_entry("C-1"))))),
        batch_result("C-2", message(block("thinking"), stop_reason="max_tokens")),
    ])

    results, log = wpg.call_claude_batch(controls, AUDITORS)

    assert results["C-1"]["control_id"] == "C-1"
    assert isinstance(results["C-2"], ValueError) and "no text block" in str(results["C-2"])
    assert log["token_totals"]["output_tokens"] == 40  # both answers are counted
    assert [r["raw_response"] is None for r in log["responses"]] == [False, True]


def test_the_run_is_incomplete_when_one_answer_has_no_text(monkeypatch):
    use_batch(monkeypatch, [
        batch_result("C-1", message(block("thinking"), block("text", json.dumps(model_entry("C-1"))))),
        batch_result("C-2", message(block("thinking"), stop_reason="max_tokens")),
    ])

    result = wpg.generate_work_program(make_rcm("C-1", "C-2"), AUDITORS)

    assert result["run_status"] == "incomplete"
    assert result["failed_controls"] == ["C-2"]
