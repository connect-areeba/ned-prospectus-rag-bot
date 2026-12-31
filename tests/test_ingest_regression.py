"""Non-intrusive regression tests for original ingest.py table parsing and chunking."""

from __future__ import annotations

from ingest import (
    chunk_document_structure_aware,
    parse_markdown_table_to_rows,
    process_page_tables_and_text,
)


def test_parse_markdown_table_repeats_headers_and_carries_across_pages():
    table_1 = [
        "| Category | CE | ME | CS |",
        "| --- | --- | --- | --- |",
        "| **Karachi Board** | | | |",
        "| R-1(a) | 105 | 22 | 56 |",
    ]
    rows_1, headers = parse_markdown_table_to_rows(table_1)
    assert headers == ["Category", "CE", "ME", "CS"]
    assert len(rows_1) == 1
    assert "Sub-Category/Board: Karachi Board" in rows_1[0]
    assert "CE: 105" in rows_1[0]
    assert "CS: 56" in rows_1[0]

    rows_2, carried = parse_markdown_table_to_rows(["| R-1(b) | 12 | 5 | 8 |"], carried_headers=headers)
    assert carried == headers
    assert "Category: R-1(b)" in rows_2[0]
    assert "ME: 5" in rows_2[0]


def test_process_page_tables_and_structure_aware_chunking():
    pages = [
        {
            "pdf_page": 80,
            "printed_page": 73,
            "text": (
                "CHAPTER 5 SEAT ALLOCATION\n\n"
                "| Code | Seats |\n|---|---|\n| R-1(a) | 1464 |\n\n"
                "Additional notes for regular scheme applicants."
            ),
        }
    ]
    processed = process_page_tables_and_text(pages)
    assert "[Table Content (Structured Rows)]:" in processed[0]["text"]
    assert "Code: R-1(a) | Seats: 1464" in processed[0]["text"]

    chunks = chunk_document_structure_aware(processed, target_chars=500, overlap_chars=100)
    assert len(chunks) >= 1
    assert chunks[0]["pdf_page"] == 80
    assert chunks[0]["printed_page"] == 73
    assert "CHAPTER 5" in chunks[0]["section"]
