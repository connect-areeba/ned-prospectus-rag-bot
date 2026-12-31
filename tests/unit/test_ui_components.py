"""Unit tests for accessible UI HTML renderers and responsive CSS rules."""

from __future__ import annotations

import pytest

from ned_assistant.generation.citations import SourceCitation
from ned_assistant.ui.components import (
    render_citation_cards_html,
    render_copy_button_html,
    render_disclaimer_banner_html,
    render_header_html,
    render_loading_indicator_html,
)
from ned_assistant.ui.styles import APP_CSS


@pytest.mark.unit
def test_ui_styles_include_mobile_media_query_and_focus_visible():
    assert "@media (max-width: 768px)" in APP_CSS
    assert "focus-visible" in APP_CSS


@pytest.mark.unit
def test_render_header_and_disclaimer_escape_html_and_include_year():
    header = render_header_html(prospectus_year="2025", retrieval_badge="Hybrid RAG")
    assert "NED AI Admission Assistant" in header
    assert "Prospectus 2025" in header
    assert "Hybrid RAG" in header

    disclaimer = render_disclaimer_banner_html()
    assert "Unofficial Student-Built Assistant" in disclaimer
    assert "2025" in disclaimer


@pytest.mark.unit
def test_render_citation_cards_and_copy_button():
    citations = [
        SourceCitation(
            printed_page=93,
            pdf_page=100,
            section="8.1 FEE AND CHARGES",
            excerpt="Admission fee is Rs. 51,930/- <script>alert(1)</script>",
            score=0.95,
        )
    ]
    cards_html = render_citation_cards_html(citations)
    assert "Page 93" in cards_html
    assert "8.1 FEE AND CHARGES" in cards_html
    # Must escape raw HTML/script tags to prevent XSS
    assert "<script>" not in cards_html
    assert "&lt;script&gt;" in cards_html

    copy_html = render_copy_button_html("Sample answer", button_id="btn_1")
    assert "navigator.clipboard.writeText" in copy_html
    assert "btn_1" in copy_html

    loader_html = render_loading_indicator_html()
    assert 'role="status"' in loader_html
