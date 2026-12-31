"""
retrieve.py - Backward-compatible retrieval interface delegating to HybridRetriever.
Formats retrieved chunks as `[Page N, Section X]` using printed prospectus page numbers.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.retrieval.hybrid import HybridRetriever, RetrievalResult  # noqa: E402

_retriever: HybridRetriever | None = None


def get_retriever() -> HybridRetriever:
    """Return singleton HybridRetriever instance."""
    global _retriever
    if _retriever is None:
        _retriever = HybridRetriever()
    return _retriever


def retrieve_structured(query: str, k: int = 5) -> RetrievalResult:
    """Return structured RetrievalResult with chunks, scores, and language metadata."""
    return get_retriever().retrieve(query=query, top_k=k)


def retrieve(query: str, k: int = 5) -> str:
    """Perform hybrid retrieval and return formatted `[Page N, Section X]` context string."""
    result = retrieve_structured(query=query, k=k)
    return result.format_context()
