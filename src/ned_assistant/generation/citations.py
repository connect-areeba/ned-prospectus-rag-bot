"""Structured source citation cards and page-number verification."""

from __future__ import annotations

import re

from pydantic import BaseModel

from ned_assistant.retrieval.reranker import RetrievedChunk

_PAGE_CITE_RE = re.compile(
    r"(?:\b(?:p|pp)\.?\s*(\d+)(?:\s*[-–]\s*(\d+))?|\bPage\s+(\d+))",
    re.IGNORECASE,
)
_CURRENCY_AMOUNT_RE = re.compile(r"(?:Rs\.?|US\$)\s*([\d,]+)", re.IGNORECASE)
_PERCENT_RE = re.compile(r"\b(\d{1,3}(?:\.\d+)?)\s*%")


class SourceCitation(BaseModel):
    """UI-ready source citation card derived from retrieved prospectus chunks."""

    printed_page: int
    pdf_page: int
    section: str
    prospectus_year: str = "2025"
    excerpt: str
    score: float = 0.0


def build_citations_from_chunks(
    chunks: list[RetrievedChunk],
    max_excerpt_chars: int = 240,
) -> list[SourceCitation]:
    """Deduplicate retrieved chunks by (printed_page, section) into citation cards."""
    seen: set[tuple[int, str]] = set()
    citations: list[SourceCitation] = []

    for chunk in chunks:
        key = (chunk.printed_page, chunk.section)
        if key in seen:
            continue
        seen.add(key)
        compact = " ".join(chunk.text.split())
        excerpt = (
            compact[:max_excerpt_chars].rstrip() + "..."
            if len(compact) > max_excerpt_chars
            else compact
        )
        citations.append(
            SourceCitation(
                printed_page=chunk.printed_page,
                pdf_page=chunk.pdf_page,
                section=chunk.section,
                prospectus_year=chunk.prospectus_year,
                excerpt=excerpt,
                score=chunk.rerank_score,
            )
        )
    return citations


def extract_cited_pages(answer_text: str) -> list[int]:
    """Extract all printed page numbers cited in an assistant response."""
    pages: list[int] = []
    for match in _PAGE_CITE_RE.finditer(answer_text):
        p1, p2, p3 = match.group(1), match.group(2), match.group(3)
        if p1:
            start = int(p1)
            pages.append(start)
            if p2:
                end = int(p2)
                if start < end <= start + 10:
                    pages.extend(range(start + 1, end + 1))
        elif p3:
            pages.append(int(p3))
    return sorted(set(pages))


def verify_citations_against_chunks(
    answer_text: str,
    chunks: list[RetrievedChunk],
) -> list[int]:
    """
    Return any cited page numbers in `answer_text` that do NOT appear in `chunks`
    (checking both printed_page and pdf_page). Empty list means all citations are valid.
    """
    cited = extract_cited_pages(answer_text)
    if not cited:
        return []
    valid_pages: set[int] = set()
    for chunk in chunks:
        valid_pages.add(chunk.printed_page)
        valid_pages.add(chunk.pdf_page)
    return [page for page in cited if page not in valid_pages]


def verify_numeric_claims_against_chunks(
    answer_text: str,
    chunks: list[RetrievedChunk],
) -> list[str]:
    """
    Verify that currency amounts (Rs. X) and percentages (X%) stated in `answer_text`
    appear in the retrieved prospectus chunks. Returns unverified figures.
    """
    if not chunks:
        return []
    corpus_normalized = "\n".join(c.text for c in chunks).replace(",", "").lower()

    unverified: list[str] = []
    seen: set[str] = set()

    for match in _CURRENCY_AMOUNT_RE.finditer(answer_text):
        raw_num = match.group(1)
        clean_num = raw_num.replace(",", "")
        token = f"Rs.{raw_num}"
        if clean_num not in corpus_normalized and token not in seen:
            seen.add(token)
            unverified.append(token)

    for match in _PERCENT_RE.finditer(answer_text):
        pct = match.group(1)
        token = f"{pct}%"
        if f"{pct}%" not in corpus_normalized and f"{pct} %" not in corpus_normalized and token not in seen:
            seen.add(token)
            unverified.append(token)

    return unverified
