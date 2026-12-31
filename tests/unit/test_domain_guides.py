"""Unit tests for Phase 6 source-grounded admission domain guides."""

from __future__ import annotations

import pytest

from ned_assistant.domain.guides import (
    PROSPECTUS_STALENESS_NOTICE,
    SUGGESTED_QUESTIONS_BILINGUAL,
    UNOFFICIAL_DISCLAIMER,
    get_guide_by_id,
    list_guides,
)


@pytest.mark.unit
def test_all_six_admission_domains_present():
    guides = list_guides()
    ids = {g.id for g in guides}
    assert ids == {"programs", "eligibility", "documents", "procedures", "fees", "faqs"}
    for guide in guides:
        assert guide.prospectus_year == "2025"
        assert guide.source_pages
        assert len(guide.key_points) >= 3
        assert len(guide.sample_questions) >= 2
        assert "2025" in guide.staleness_notice


@pytest.mark.unit
def test_get_guide_by_id_returns_verified_fee_facts():
    fee_guide = get_guide_by_id("fees")
    assert fee_guide is not None
    joined = " ".join(fee_guide.key_points)
    assert "51,930" in joined
    assert "56,390" in joined
    assert "52,770" in joined
    assert get_guide_by_id("nonexistent") is None


@pytest.mark.unit
def test_bilingual_suggested_questions_and_disclaimers():
    langs = {q["language"] for q in SUGGESTED_QUESTIONS_BILINGUAL}
    assert "english" in langs
    assert "roman_urdu" in langs
    assert "2025" in PROSPECTUS_STALENESS_NOTICE
    assert "unofficial" in UNOFFICIAL_DISCLAIMER.lower()
