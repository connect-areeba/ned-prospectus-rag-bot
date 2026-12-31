"""Data models for prospectus pages, structured chunks, and validation reports."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ProspectusPage(BaseModel):
    """Represents one extracted page of the NED Undergraduate Prospectus."""

    pdf_page: int = Field(ge=1)
    printed_page: int = Field(ge=1)
    text: str = ""
    source: str = "ocr_txt"
    is_garbled: bool = False


class DocumentChunk(BaseModel):
    """A structure-aware, deduplicated chunk ready for lexical and vector indexing."""

    chunk_id: str
    text: str
    pdf_page: int = Field(ge=1)
    printed_page: int = Field(ge=1)
    section: str = "General Prospectus Information"
    chapter: str = "General"
    chunk_type: str = "text"
    prospectus_year: str = "2025"
    content_hash: str = ""


class IngestionValidationReport(BaseModel):
    """Validation metrics comparing extracted data against source prospectus invariants."""

    total_pages: int
    total_chunks: int
    duplicate_chunks_removed: int
    empty_pages: list[int] = Field(default_factory=list)
    short_pages: list[int] = Field(default_factory=list)
    garbled_pages: list[int] = Field(default_factory=list)
    missing_critical_markers: list[str] = Field(default_factory=list)
    table_sections_converted: int = 0
    passed: bool = True
