"""Structure-aware chunking with section/chapter metadata and duplicate detection."""

from __future__ import annotations

import hashlib
import re

from ned_assistant.ingestion.models import DocumentChunk, ProspectusPage

_HEADING_RE = re.compile(
    r"^(#+\s+.*|CHAPTER\s+\d+.*|SECTION\s+\d+.*|\d+\.\d+(?:\.\d+)?\s+[A-Z][A-Za-z\s&/(),\-]{2,70}|[A-Z][A-Z\s&/\-]{4,}:?)$"
)
_CHAPTER_RE = re.compile(r"^(?:CHAPTER\s+\d+.*|(\d+)\.\s+[A-Z][A-Za-z\s&]+)$")


def _is_section_heading(line: str) -> bool:
    """Return True for true section/chapter headings, rejecting full body sentences."""
    if not (4 <= len(line) <= 85):
        return False
    if line.endswith("."):
        return False
    return bool(_HEADING_RE.match(line))


def _normalize_for_hash(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def compute_content_hash(text: str) -> str:
    """Compute stable SHA-256 hash of normalized chunk text."""
    return hashlib.sha256(_normalize_for_hash(text).encode("utf-8")).hexdigest()


def _detect_chunk_type(text: str) -> str:
    has_table = "[Table Data]:" in text or (" | " in text and text.count(" | ") >= 2)
    if has_table:
        non_table_chars = sum(
            len(line)
            for line in text.split("\n")
            if " | " not in line and "[Table Data]:" not in line
        )
        return "table" if non_table_chars < 150 else "mixed"
    return "text"


def chunk_document_structure_aware(
    pages: list[ProspectusPage],
    target_chars: int = 1600,
    overlap_chars: int = 300,
    prospectus_year: str = "2025",
    min_chunk_chars: int = 40,
) -> list[DocumentChunk]:
    """
    Chunk prospectus pages respecting paragraph and section boundaries while
    preserving pdf_page, printed_page, chapter, section, and chunk_type metadata.
    """
    chunks: list[DocumentChunk] = []
    current_section = "General Prospectus Information"
    current_chapter = "General"
    chunk_idx = 0

    for page in pages:
        page_text = page.text.strip()
        if not page_text or len(page_text) < min_chunk_chars:
            continue

        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", page_text) if p.strip()]
        buffer: list[str] = []
        buffer_len = 0

        for para in paragraphs:
            first_line = para.split("\n")[0].strip()
            if _is_section_heading(first_line):
                cleaned_heading = first_line.lstrip("#").strip()
                current_section = cleaned_heading
                if _CHAPTER_RE.match(cleaned_heading):
                    current_chapter = cleaned_heading

            # Split overly long single paragraphs cleanly on line boundaries
            if len(para) > target_chars and not buffer:
                lines = para.split("\n")
                sub_buf: list[str] = []
                sub_len = 0
                for line in lines:
                    if sub_len + len(line) > target_chars and sub_buf:
                        chunk_text = "\n".join(sub_buf)
                        chunks.append(
                            DocumentChunk(
                                chunk_id=f"chunk_{chunk_idx}",
                                text=chunk_text,
                                pdf_page=page.pdf_page,
                                printed_page=page.printed_page,
                                section=current_section,
                                chapter=current_chapter,
                                chunk_type=_detect_chunk_type(chunk_text),
                                prospectus_year=prospectus_year,
                                content_hash=compute_content_hash(chunk_text),
                            )
                        )
                        chunk_idx += 1
                        overlap_lines = sub_buf[-3:] if len(sub_buf) > 3 else sub_buf[-1:]
                        sub_buf = [*overlap_lines, line]
                        sub_len = sum(len(item) for item in sub_buf)
                    else:
                        sub_buf.append(line)
                        sub_len += len(line)
                if sub_buf:
                    buffer = ["\n".join(sub_buf)]
                    buffer_len = len(buffer[0])
                continue

            if buffer_len + len(para) > target_chars and buffer:
                chunk_text = "\n\n".join(buffer)
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"chunk_{chunk_idx}",
                        text=chunk_text,
                        pdf_page=page.pdf_page,
                        printed_page=page.printed_page,
                        section=current_section,
                        chapter=current_chapter,
                        chunk_type=_detect_chunk_type(chunk_text),
                        prospectus_year=prospectus_year,
                        content_hash=compute_content_hash(chunk_text),
                    )
                )
                chunk_idx += 1
                last_para = buffer[-1]
                overlap_text = (
                    last_para if len(last_para) <= overlap_chars else last_para[-overlap_chars:]
                )
                buffer = [overlap_text, para]
                buffer_len = sum(len(item) for item in buffer)
            else:
                buffer.append(para)
                buffer_len += len(para)

        if buffer:
            chunk_text = "\n\n".join(buffer)
            if len(chunk_text) >= min_chunk_chars:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"chunk_{chunk_idx}",
                        text=chunk_text,
                        pdf_page=page.pdf_page,
                        printed_page=page.printed_page,
                        section=current_section,
                        chapter=current_chapter,
                        chunk_type=_detect_chunk_type(chunk_text),
                        prospectus_year=prospectus_year,
                        content_hash=compute_content_hash(chunk_text),
                    )
                )
                chunk_idx += 1

    return chunks


def deduplicate_chunks(chunks: list[DocumentChunk]) -> tuple[list[DocumentChunk], int]:
    """
    Remove exact and whitespace-normalized duplicate chunks while preserving order.
    Returns (unique_chunks, duplicate_count).
    """
    seen_hashes: set[str] = set()
    unique: list[DocumentChunk] = []
    removed = 0

    for chunk in chunks:
        c_hash = chunk.content_hash or compute_content_hash(chunk.text)
        if c_hash in seen_hashes:
            removed += 1
            continue
        seen_hashes.add(c_hash)
        unique.append(
            chunk.model_copy(
                update={"chunk_id": f"chunk_{len(unique)}", "content_hash": c_hash}
            )
        )

    return unique, removed
