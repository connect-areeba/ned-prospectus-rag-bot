"""Unit tests for deterministic offline multi-turn follow-up resolution."""

from __future__ import annotations

import pytest

from ned_assistant.generation.conversation import is_likely_followup, resolve_followup_locally


@pytest.mark.unit
def test_is_likely_followup_detects_english_and_roman_urdu_followups():
    assert is_likely_followup("What about Self Finance?") is True
    assert is_likely_followup("Aur TIEST mein?") is True
    assert is_likely_followup("Uske liye documents?") is True
    assert is_likely_followup("What is the admission fee for BS Computer Science at Main Campus?") is False


@pytest.mark.unit
def test_resolve_followup_locally_carries_prior_user_topic():
    history = [
        {"role": "user", "content": "What is the admission fee for Regular Scheme?"},
        {"role": "assistant", "content": "Rs. 51,930/- for BE/BS except BS (CT)."},
    ]
    resolved = resolve_followup_locally(history, "What about Self Finance?")
    assert "Regular Scheme" in resolved
    assert "Self Finance" in resolved

    # Standalone query is left unchanged
    standalone = "What is the hostel policy?"
    assert resolve_followup_locally(history, standalone) == standalone
    assert resolve_followup_locally([], "What about Self Finance?") == "What about Self Finance?"
