"""Unit tests for structure-aware chunking and duplicate detection."""

from __future__ import annotations

import pytest

from ned_assistant.ingestion.chunker import (
    chunk_document_structure_aware,
    deduplicate_chunks,
)
from ned_assistant.ingestion.models import ProspectusPage


@pytest.mark.unit
def test_chunk_document_preserves_section_and_page_metadata():
    pages = [
        ProspectusPage(
            pdf_page=77,
            printed_page=70,
            text=(
                "4.2 ELIGIBILITY CONDITIONS\n\n"
                "4.2.1 Applicant should be domiciled in Sindh Province, except for reserved categories.\n\n"
                "4.2.2 He/She must have passed Higher Secondary Certificate (HSC) with at least 60% marks."
            ),
        )
    ]
    chunks = chunk_document_structure_aware(pages, target_chars=500, overlap_chars=80)
    assert len(chunks) == 1
    assert chunks[0].pdf_page == 77
    assert chunks[0].printed_page == 70
    assert chunks[0].section == "4.2 ELIGIBILITY CONDITIONS"
    assert chunks[0].prospectus_year == "2025"


@pytest.mark.unit
def test_deduplicate_chunks_removes_whitespace_equivalent_duplicates():
    pages = [
        ProspectusPage(
            pdf_page=10,
            printed_page=3,
            text="This is a repeated prospectus notice with enough characters to form a valid chunk.",
        ),
        ProspectusPage(
            pdf_page=11,
            printed_page=4,
            text="This  is a   repeated prospectus notice with enough characters to form a valid chunk.",
        ),
    ]
    chunks = chunk_document_structure_aware(pages)
    unique, removed = deduplicate_chunks(chunks)
    assert len(chunks) == 2
    assert len(unique) == 1
    assert removed == 1
    assert unique[0].chunk_id == "chunk_0"
