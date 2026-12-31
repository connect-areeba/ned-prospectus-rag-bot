"""Regression tests for bilingual English, Roman Urdu, and spelling-variant query normalization."""

from __future__ import annotations

import pytest

from ned_assistant.bilingual.glossary import expand_bilingual_query
from ned_assistant.bilingual.language import detect_language
from ned_assistant.retrieval.normalizer import normalize_query


@pytest.mark.regression
@pytest.mark.parametrize(
    ("query", "expected_lang", "expected_terms"),
    [
        ("BCIT ki feesein kitnee hain?", "roman_urdu", ["fee", "computer science"]),
        ("NED mein daakhla ke liye kaghazat chahye", "roman_urdu", ["admission", "required documents"]),
        ("What is the admission fee kitni hai for TIEST?", "mixed", ["thar institute", "fee"]),
        ("What is the eligiability for CSE?", "english", ["eligibility", "computer systems"]),
        ("Regular aur Self Finance mein kya farq hai?", "roman_urdu", ["difference", "self finance"]),
    ],
)
def test_bilingual_normalization_regression(query: str, expected_lang: str, expected_terms: list[str]):
    assert detect_language(query).language == expected_lang
    expanded = expand_bilingual_query(query).lower()
    for term in expected_terms:
        assert term in expanded


@pytest.mark.regression
def test_exact_code_extraction_regression():
    nq = normalize_query("Compare R-1(a), SF-6, and section 4.4.1")
    assert "R-1(A)" in nq.exact_codes
    assert "SF-6" in nq.exact_codes
    assert "4.4.1" in nq.exact_codes
