"""Unit tests for prospectus page loading, offset mapping, and garbled-page detection."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.exceptions import IngestionError
from ned_assistant.ingestion.loader import (
    clean_page_text,
    get_printed_page,
    is_page_garbled,
    load_pages_from_ocr_txt,
    load_prospectus_pages,
)


@pytest.mark.unit
def test_printed_page_offset_mapping():
    assert get_printed_page(1) == 1
    assert get_printed_page(7) == 7
    assert get_printed_page(8) == 1
    assert get_printed_page(76) == 69
    assert get_printed_page(78) == 71
    assert get_printed_page(100) == 93


@pytest.mark.unit
def test_clean_page_text_removes_running_headers_and_footers():
    raw = (
        "UNDERGRADUATE * NED UNIVERSITY\n"
        "PROSPECTUS 2025 OF ENGINEERING & TECHNOLOGY\n\n"
        "4.2 ELIGIBILITY CONDITIONS\n"
        "Applicant should be domiciled in Sindh Province.\n"
        "www.neduet.edu.pk\n"
        ") NEDUET Official\n"
    )
    cleaned = clean_page_text(raw)
    assert "4.2 ELIGIBILITY CONDITIONS" in cleaned
    assert "domiciled in Sindh Province" in cleaned
    assert "www.neduet.edu.pk" not in cleaned
    assert "NEDUET Official" not in cleaned


@pytest.mark.unit
def test_is_page_garbled_detects_rotated_landscape_ocr():
    garbled = "e 5 peog ulppnelz Woy (Sy/e2s9WILIOD/e9U;A!9¢ Ja;ndWoD/|e9!pa;-91q/Bujeeu!6uz-e1d) ISH"
    clean = "4.4.1 Merit Score is calculated using 40% HSC-I and 60% Entry Test."
    assert is_page_garbled(garbled) is True
    assert is_page_garbled(clean) is False


@pytest.mark.unit
def test_load_prospectus_pages_merges_vision_cache_over_ocr_txt(tmp_path: Path):
    ocr_txt = tmp_path / "ocr.txt"
    ocr_txt.write_text(
        "===== PAGE 1 =====\nCover page\n===== PAGE 80 =====\ne 5 peog ulppnelz Woy\n",
        encoding="utf-8",
    )
    cache_dir = tmp_path / "pages"
    cache_dir.mkdir()
    (cache_dir / "page_80.json").write_text(
        '{"pdf_page": 80, "printed_page": 73, "text": "| Code | Seats |\\n|---|---|\\n| R-1(a) | 1464 |"}',
        encoding="utf-8",
    )

    pages = load_prospectus_pages(pages_dir=cache_dir, ocr_txt_path=ocr_txt)
    assert len(pages) == 2
    assert pages[1].pdf_page == 80
    assert pages[1].source == "vision_cache"
    assert pages[1].is_garbled is False
    assert "R-1(a)" in pages[1].text


@pytest.mark.unit
def test_load_pages_from_missing_ocr_txt_raises(tmp_path: Path):
    with pytest.raises(IngestionError):
        load_pages_from_ocr_txt(tmp_path / "does_not_exist.txt")
