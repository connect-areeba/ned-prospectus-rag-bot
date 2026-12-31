"""Unit tests for HybridRetriever RRF fusion and BM25 fallback."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.hybrid import HybridRetriever
from ned_assistant.retrieval.vector_store import LocalVectorStore


def _build_fixture_stores(tmp_path: Path):
    vs = LocalVectorStore(db_path=tmp_path / "vs.db")
    bm25 = BM25Index(index_path=tmp_path / "bm25.json")

    ids = ["c0", "c1"]
    docs = [
        "Merit score is 40% HSC-I and 60% Entry Test score per section 4.4.1.",
        "Admission fee for local students is Rs. 51,930/- under section 8.1.",
    ]
    metas = [
        {"pdf_page": 78, "printed_page": 71, "section": "4.4 MERIT FORMULA"},
        {"pdf_page": 100, "printed_page": 93, "section": "8.1 FEE AND CHARGES"},
    ]
    vs.add(ids=ids, documents=docs, metadatas=metas, embeddings=[[1.0, 0.0], [0.0, 1.0]])
    bm25.build(ids=ids, documents=docs, metadatas=metas)
    return vs, bm25


@pytest.mark.unit
def test_hybrid_retriever_fuses_dense_and_bm25(tmp_path: Path):
    vs, bm25 = _build_fixture_stores(tmp_path)
    settings = Settings(_env_file=None)
    retriever = HybridRetriever(
        settings=settings,
        vector_store=vs,
        bm25_index=bm25,
        embed_fn=lambda _: [1.0, 0.0],
    )
    res = retriever.retrieve("What is the merit formula?", top_k=2)
    assert res.mode == "hybrid"
    assert len(res.chunks) == 2
    assert res.chunks[0].printed_page == 71
    assert "[Page 71, Section 4.4 MERIT FORMULA]" in res.format_context()


@pytest.mark.unit
def test_hybrid_retriever_falls_back_to_bm25_when_embed_fails(tmp_path: Path):
    vs, bm25 = _build_fixture_stores(tmp_path)
    settings = Settings(_env_file=None)

    def _failing_embed(_: str) -> list[float]:
        raise RuntimeError("API offline")

    retriever = HybridRetriever(
        settings=settings,
        vector_store=vs,
        bm25_index=bm25,
        embed_fn=_failing_embed,
    )
    res = retriever.retrieve("admission fee 51930", top_k=1)
    assert res.mode == "bm25_only"
    assert len(res.chunks) == 1
    assert res.chunks[0].printed_page == 93


@pytest.mark.unit
def test_hybrid_retriever_marks_out_of_domain_as_low_confidence(tmp_path: Path):
    vs, bm25 = _build_fixture_stores(tmp_path)
    settings = Settings(_env_file=None)
    retriever = HybridRetriever(
        settings=settings,
        vector_store=vs,
        bm25_index=bm25,
        embed_fn=lambda _: [0.0, 1.0],
    )
    res = retriever.retrieve("Can I pay fees in Bitcoin?", top_k=2)
    assert res.is_low_confidence is True
