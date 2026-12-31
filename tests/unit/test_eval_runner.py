"""Unit tests for the evaluation benchmark runner across BM25, dense, and hybrid modes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.evaluation.runner import run_retrieval_benchmark
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.hybrid import HybridRetriever
from ned_assistant.retrieval.vector_store import LocalVectorStore


@pytest.mark.unit
def test_run_retrieval_benchmark_writes_json_and_markdown_reports(tmp_path: Path, monkeypatch):
    dataset = [
        {
            "id": "q1",
            "category": "factual_fees",
            "language": "english",
            "query": "What is the admission fee?",
            "expected_pages": [93],
            "expected_keywords": ["51,930"],
            "expect_unanswerable": False,
            "expect_ambiguous": False,
        },
        {
            "id": "q2",
            "category": "unanswerable_ood",
            "language": "english",
            "query": "Can I pay using Bitcoin?",
            "expected_pages": [],
            "expected_keywords": [],
            "expect_unanswerable": True,
            "expect_ambiguous": False,
        },
    ]
    dataset_path = tmp_path / "dataset.json"
    dataset_path.write_text(json.dumps(dataset), encoding="utf-8")

    bm25_path = tmp_path / "bm25.json"
    vs_path = tmp_path / "vs.db"
    bm25 = BM25Index(index_path=bm25_path)
    bm25.build(
        ids=["c1"],
        documents=["Admission fee for local students is Rs. 51,930/- under section 8.1."],
        metadatas=[{"pdf_page": 100, "printed_page": 93, "section": "8.1 FEE AND CHARGES"}],
    )
    bm25.save()

    vs = LocalVectorStore(db_path=vs_path)
    vs.add(
        ids=["c1"],
        documents=["Admission fee for local students is Rs. 51,930/- under section 8.1."],
        metadatas=[{"pdf_page": 100, "printed_page": 93, "section": "8.1 FEE AND CHARGES"}],
        embeddings=[[1.0, 0.0]],
    )

    monkeypatch.setattr(HybridRetriever, "_embed_query", lambda self, _: [1.0, 0.0])

    settings = Settings(
        _env_file=None,
        GEMINI_API_KEY="AIzaFakeTestKeyForUnitRunnerOnly123456",
        bm25_index_path=bm25_path,
        vector_db_path=vs_path,
    )
    out_dir = tmp_path / "results"
    summaries = run_retrieval_benchmark(
        dataset_path=dataset_path,
        output_dir=out_dir,
        settings=settings,
        top_k=3,
        include_dense=True,
    )

    assert "baseline_raw_bm25" in summaries
    assert "upgraded_bilingual_bm25_rerank" in summaries
    assert "baseline_dense_only" in summaries
    assert "upgraded_hybrid_rrf_rerank" in summaries
    assert (out_dir / "benchmark_summary.json").exists()
    assert (out_dir / "benchmark_report.md").exists()
