"""Pure HTML renderers for accessible UI elements, citation cards, and copy controls."""

from __future__ import annotations

import html
import json

from ned_assistant.domain.guides import PROSPECTUS_STALENESS_NOTICE, UNOFFICIAL_DISCLAIMER
from ned_assistant.generation.citations import SourceCitation


def render_header_html(prospectus_year: str = "2025", retrieval_badge: str = "Hybrid RAG") -> str:
    """Render semantic page header with skip-to-content link, prospectus year, and capability badges."""
    year = html.escape(prospectus_year)
    badge = html.escape(retrieval_badge)
    return (
        '<a href="#ned-main-content" class="ned-skip-link">Skip to chat assistant</a>'
        '<header class="ned-header" role="banner">'
        '<h1 class="ned-title">NED AI Admission Assistant</h1>'
        '<p class="ned-subtitle">'
        "Grounded Q&amp;A for NED University of Engineering &amp; Technology (English &amp; Roman Urdu)"
        "</p>"
        '<div class="ned-badge-row">'
        f'<span class="ned-badge">Prospectus {year}</span>'
        f'<span class="ned-badge">{badge}</span>'
        '<span class="ned-badge">Page-Cited Answers</span>'
        "</div>"
        "</header>"
        '<div id="ned-main-content" tabindex="-1"></div>'
    )


def render_disclaimer_banner_html() -> str:
    """Render unofficial student-built assistant and prospectus-year staleness notice."""
    return (
        '<div class="ned-disclaimer" role="note" aria-label="Unofficial assistant disclaimer">'
        f"<strong>Disclaimer:</strong> {html.escape(UNOFFICIAL_DISCLAIMER)}<br/>"
        f"{html.escape(PROSPECTUS_STALENESS_NOTICE)}"
        "</div>"
    )


def render_citation_cards_html(citations: list[SourceCitation]) -> str:
    """Render responsive HTML cards showing printed page, section, year, and excerpt."""
    if not citations:
        return ""
    cards: list[str] = []
    for cite in citations[:4]:
        header = (
            f"Prospectus {html.escape(cite.prospectus_year)} &bull; "
            f"Page {cite.printed_page} &bull; {html.escape(cite.section)}"
        )
        excerpt = html.escape(cite.excerpt)
        cards.append(
            '<article class="citation-card" aria-label="Prospectus source citation">'
            f'<div class="citation-card-header">{header}</div>'
            f'<div class="citation-card-excerpt">{excerpt}</div>'
            "</article>"
        )
    return f'<section class="citation-grid" aria-label="Source citations">{"".join(cards)}</section>'


def render_loading_indicator_html(label: str = "Searching prospectus & verifying citations...") -> str:
    """Render accessible status loader while retrieval and generation execute."""
    return (
        '<div class="organic-loader" role="status" aria-live="polite">'
        '<span class="pulse-dot"></span>'
        '<span class="pulse-dot"></span>'
        '<span class="pulse-dot"></span>'
        f"<span>{html.escape(label)}</span>"
        "</div>"
    )


def render_copy_button_html(text: str, button_id: str) -> str:
    """Render a lightweight self-contained clipboard copy button for Streamlit components.html."""
    safe_id = html.escape(button_id)
    json_text = json.dumps(text)
    return f"""
    <div style="display:flex;align-items:center;gap:8px;font-family:sans-serif;">
      <button id="{safe_id}" type="button"
        aria-label="Copy response to clipboard"
        style="background:#FFFFFF;color:#1F364D;border:1.5px solid #A6BED4;border-radius:10px;
               padding:4px 12px;font-size:12px;font-weight:600;cursor:pointer;">
        Copy response
      </button>
      <span id="{safe_id}_status" style="font-size:12px;color:#304D6D;"></span>
    </div>
    <script>
      (function() {{
        const btn = document.getElementById("{safe_id}");
        const status = document.getElementById("{safe_id}_status");
        const payload = {json_text};
        btn.addEventListener("click", async () => {{
          try {{
            await navigator.clipboard.writeText(payload);
            status.textContent = "Copied!";
            setTimeout(() => {{ status.textContent = ""; }}, 2000);
          }} catch (e) {{
            status.textContent = "Copy unavailable in this browser";
          }}
        }});
      }})();
    </script>
    """
