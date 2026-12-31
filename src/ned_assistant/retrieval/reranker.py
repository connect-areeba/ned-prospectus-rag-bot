"""Lightweight deterministic reranker boosting exact codes, section headers, and key terms."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, Field

from ned_assistant.retrieval.normalizer import NormalizedQuery

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS: frozenset[str] = frozenset(
    {
        "the",
        "is",
        "are",
        "a",
        "an",
        "of",
        "for",
        "in",
        "to",
        "and",
        "or",
        "what",
        "how",
        "me",
        "my",
        "can",
        "i",
        "kya",
        "hai",
        "hain",
        "ka",
        "ki",
        "ke",
        "ko",
        "mein",
    }
)


class RetrievedChunk(BaseModel):
    """A single retrieved prospectus chunk with provenance and scoring metadata."""

    chunk_id: str
    text: str
    pdf_page: int
    printed_page: int
    section: str = "General Prospectus Information"
    chapter: str = "General"
    prospectus_year: str = "2025"
    score: float = 0.0
    dense_score: float = 0.0
    bm25_score: float = 0.0
    rerank_score: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def citation_header(self) -> str:
        return f"[Page {self.printed_page}, Section {self.section}]"


def _content_terms(text: str) -> set[str]:
    return {t for t in _WORD_RE.findall(text.lower()) if len(t) > 1 and t not in _STOPWORDS}


def rerank_chunks(
    normalized_query: NormalizedQuery,
    candidates: list[RetrievedChunk],
    top_k: int = 5,
) -> list[RetrievedChunk]:
    """
    Rerank hybrid candidates using exact code matching (R-1, SF-6, 4.4.1),
    section-heading overlap, and query-term coverage while preserving fusion score.
    """
    if not candidates:
        return []

    query_terms = _content_terms(normalized_query.expanded)
    exact_codes = [c.lower() for c in normalized_query.exact_codes]

    reranked: list[RetrievedChunk] = []
    for chunk in candidates:
        doc_lower = chunk.text.lower()
        section_lower = chunk.section.lower()

        # 1. Exact code boost (e.g., R-1(a), SF-6, 4.4.1)
        code_bonus = 0.0
        for code in exact_codes:
            if code in doc_lower or code in section_lower:
                code_bonus += 0.25

        # 2. Section heading relevance boost
        section_terms = _content_terms(section_lower)
        section_overlap = (
            len(query_terms & section_terms) / max(len(query_terms), 1)
            if query_terms
            else 0.0
        )

        # 3. Document term coverage boost
        doc_terms = _content_terms(doc_lower)
        term_coverage = (
            len(query_terms & doc_terms) / max(len(query_terms), 1)
            if query_terms
            else 0.0
        )

        # 4. Slight penalty for very short/noisy chunks (e.g., cover pages)
        length_penalty = -0.10 if len(chunk.text.strip()) < 140 else 0.0

        final_score = (
            chunk.score
            + (0.15 * term_coverage)
            + (0.15 * section_overlap)
            + code_bonus
            + length_penalty
        )
        reranked.append(chunk.model_copy(update={"rerank_score": round(final_score, 6)}))

    reranked.sort(key=lambda c: c.rerank_score, reverse=True)
    return reranked[:top_k]
