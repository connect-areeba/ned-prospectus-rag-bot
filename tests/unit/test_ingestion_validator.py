"""Unit and real-corpus validation tests for prospectus ingestion."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.ingestion.chunker import chunk_document_structure_aware, deduplicate_chunks
from ned_assistant.ingestion.loader import load_pages_from_ocr_txt
from ned_assistant.ingestion.tables import process_page_tables_and_text
from ned_assistant.ingestion.validator import validate_ingestion

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.integration
def test_real_prospectus_ocr_passes_ingestion_validation():
    ocr_path = REPO_ROOT / "data" / "UGProspectus2025_ocr.txt"
    pages = load_pages_from_ocr_txt(ocr_path)
    processed, table_count = process_page_tables_and_text(pages)
    raw_chunks = chunk_document_structure_aware(processed)
    chunks, dup_removed = deduplicate_chunks(raw_chunks)

    report = validate_ingestion(
        pages=processed,
        chunks=chunks,
        duplicate_chunks_removed=dup_removed,
        table_sections_converted=table_count,
    )

    assert report.total_pages == 122
    assert report.total_chunks > 200
    assert report.missing_critical_markers == []
    assert report.passed is True
