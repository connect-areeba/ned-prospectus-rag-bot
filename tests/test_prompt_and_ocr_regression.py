"""Non-intrusive regression tests for original ask.py prompt injection and ocr_pipeline.py offset."""

from __future__ import annotations

from pathlib import Path

from ask import load_system_prompt_with_context
from ocr_pipeline import get_printed_page

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_system_prompt_and_exact_context_replacement():
    prompt_file = REPO_ROOT / "systemprompt.txt"
    assert prompt_file.exists()
    raw = prompt_file.read_text(encoding="utf-8")
    assert "{context}" in raw

    rendered = load_system_prompt_with_context("[Page 93, Section 8.1] Rs. 51,930/-")
    assert "{context}" not in rendered
    assert "[Page 93, Section 8.1] Rs. 51,930/-" in rendered
    assert "NED Guide" in rendered


def test_ocr_pipeline_printed_page_offset():
    assert get_printed_page(1) == 1
    assert get_printed_page(7) == 7
    assert get_printed_page(8) == 1
    assert get_printed_page(76) == 69
    assert get_printed_page(78) == 71
    assert get_printed_page(100) == 93
