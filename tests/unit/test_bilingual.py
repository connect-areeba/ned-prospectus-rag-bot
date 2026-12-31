"""Unit tests for English, Roman Urdu, and mixed bilingual detection and glossary expansion."""

from __future__ import annotations

import pytest

from ned_assistant.bilingual.glossary import expand_bilingual_query
from ned_assistant.bilingual.language import detect_language


@pytest.mark.unit
@pytest.mark.parametrize(
    ("query", "expected_lang"),
    [
        ("What is the fee structure for first year at Main Campus?", "english"),
        ("How many seats are in R-1(a) for SE?", "english"),
        ("NED mein dakhla lene ka tareeqa kya hai?", "roman_urdu"),
        ("BCIT ki semester fees kitni hai?", "roman_urdu"),
        ("What is the fees kitni hai for BSCS?", "mixed"),
        ("Can you explain merit kaise banta hai?", "mixed"),
    ],
)
def test_detect_language(query: str, expected_lang: str):
    result = detect_language(query)
    assert result.language == expected_lang


@pytest.mark.unit
def test_expand_bilingual_query_maps_roman_urdu_and_abbreviations():
    expanded = expand_bilingual_query("BCIT mein dakhla ke liye kya kagazat chahiye?")
    lower = expanded.lower()
    assert "admission" in lower
    assert "required documents" in lower
    assert "bs computer science" in lower


@pytest.mark.unit
def test_expand_bilingual_query_preserves_plain_english_without_noise():
    query = "What is the hostel policy?"
    assert expand_bilingual_query(query) == query
