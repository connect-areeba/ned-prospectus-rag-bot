"""Unit tests for Roman Urdu spelling variant and typo normalization."""

from __future__ import annotations

import pytest

from ned_assistant.bilingual.spelling import normalize_bilingual_spelling


@pytest.mark.unit
@pytest.mark.parametrize(
    ("raw", "expected_substrings"),
    [
        ("BCIT ki feesein kitnee hain?", ["fees", "kitni"]),
        ("NED mein daakhla ka tareeka aur kaghazat chahye", ["dakhla", "tareeqa", "kagazat", "chahiye"]),
        ("What is the eligiability and agregate for hostal?", ["eligibility", "aggregate", "hostel"]),
        ("R-1(a) selffinance scholership domicyle", ["R-1(a)", "self finance", "scholarship", "domicile"]),
    ],
)
def test_normalize_bilingual_spelling(raw: str, expected_substrings: list[str]):
    normalized = normalize_bilingual_spelling(raw)
    for expected in expected_substrings:
        assert expected in normalized
