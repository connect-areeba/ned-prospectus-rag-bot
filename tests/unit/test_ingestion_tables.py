"""Unit tests for markdown table conversion and structured fee normalization."""

from __future__ import annotations

import pytest

from ned_assistant.ingestion.models import ProspectusPage
from ned_assistant.ingestion.tables import (
    normalize_structured_fee_lines,
    parse_markdown_table_to_rows,
    process_page_tables_and_text,
)


@pytest.mark.unit
def test_parse_markdown_table_repeats_headers_and_carries_across_pages():
    table_page_1 = [
        "| Category | CE | ME | CS |",
        "| --- | --- | --- | --- |",
        "| **Regular Scheme** | | | |",
        "| R-1(a) | 105 | 22 | 56 |",
    ]
    rows1, headers = parse_markdown_table_to_rows(table_page_1)
    assert headers == ["Category", "CE", "ME", "CS"]
    assert len(rows1) == 1
    assert "Category: Regular Scheme" in rows1[0]
    assert "CE: 105" in rows1[0]
    assert "CS: 56" in rows1[0]

    # Continuation table on next page omits headers
    table_page_2 = ["| R-1(b) | 12 | 5 | 8 |"]
    rows2, carried = parse_markdown_table_to_rows(table_page_2, carried_headers=headers)
    assert carried == headers
    assert "Category: R-1(b)" in rows2[0]
    assert "CE: 12" in rows2[0]


@pytest.mark.unit
def test_normalize_structured_fee_lines():
    raw = "All BE, BS & B. Arch except BS (CT)   Rs. 51,930/-\nBS (CT) Programmes   Rs. 56,390/-"
    normalized = normalize_structured_fee_lines(raw)
    assert "All BE, BS & B. Arch except BS (CT): Rs. 51,930/-" in normalized
    assert "BS (CT) Programmes: Rs. 56,390/-" in normalized


@pytest.mark.unit
def test_process_page_tables_and_text_counts_tables():
    pages = [
        ProspectusPage(
            pdf_page=80,
            printed_page=73,
            text="Intro\n| Prog | Seats |\n|---|---|\n| CS | 56 |\nOutro",
        )
    ]
    processed, count = process_page_tables_and_text(pages)
    assert count == 1
    assert "[Table Data]:" in processed[0].text
    assert "Prog: CS | Seats: 56" in processed[0].text
