"""Integration and performance benchmark tests for cached vector & BM25 retrieval."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.ingestion.pipeline import run_ingestion_pipeline
from ned_assistant.retrieval.hybrid import HybridRetriever

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.integration
def test_retrieval_latency_benchmark_under_100ms(tmp_path: Path):
    """Verify repeated lexical+rerank queries execute in under 100ms per query on full corpus."""
    settings = Settings(
        _env_file=None,
        ocr_txt_path=REPO_ROOT / "data" / "UGProspectus2025_ocr.txt",
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
        cache_dir=REPO_ROOT / ".cache",
    )
    run_ingestion_pipeline(settings=settings, build_dense=False)
    retriever = HybridRetriever(settings=settings)

    queries = [
        "What is the admission fee for BS (CT)?",
        "BCIT ki semester fees kitni hai?",
        "What original documents are required for admission?",
        "What is the merit formula?",
        "How many seats are in R-1(a)?",
    ]
    # Warm-up
    retriever.retrieve(queries[0], top_k=5, use_dense=False)

    t0 = time.perf_counter()
    for q in queries:
        res = retriever.retrieve(q, top_k=5, use_dense=False)
        assert len(res.chunks) == 5
    avg_ms = ((time.perf_counter() - t0) * 1000) / len(queries)
    assert avg_ms < 100.0
