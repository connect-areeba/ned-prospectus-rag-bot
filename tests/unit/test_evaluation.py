"""Unit tests for evaluation dataset loading and metric calculations."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.evaluation.dataset import EvalCase, load_eval_dataset
from ned_assistant.evaluation.metrics import (
    compute_case_retrieval_metrics,
    summarize_eval_results,
)
from ned_assistant.retrieval.hybrid import RetrievalResult
from ned_assistant.retrieval.normalizer import normalize_query
from ned_assistant.retrieval.reranker import RetrievedChunk

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.unit
def test_load_eval_dataset_covers_all_required_categories():
    cases = load_eval_dataset(REPO_ROOT / "eval" / "dataset.json")
    assert len(cases) >= 20
    langs = {c.language for c in cases}
    assert {"english", "roman_urdu", "mixed"}.issubset(langs)
    assert any(c.expect_unanswerable for c in cases)
    assert any(c.expect_ambiguous for c in cases)


@pytest.mark.unit
def test_compute_metrics_and_summary():
    case_ok = EvalCase(
        id="t1",
        category="factual_fees",
        language="english",
        query="What is the admission fee?",
        expected_pages=[93],
        expected_keywords=["51,930"],
    )
    res_ok = RetrievalResult(
        query=normalize_query(case_ok.query),
        chunks=[
            RetrievedChunk(
                chunk_id="c1",
                text="Admission fee is Rs. 51,930/-.",
                pdf_page=100,
                printed_page=93,
                section="8.1 FEE AND CHARGES",
                rerank_score=0.9,
            )
        ],
        mode="hybrid",
        top_score=0.9,
    )
    m_ok = compute_case_retrieval_metrics(case_ok, res_ok, latency_ms=5.0)
    assert m_ok.page_hit is True
    assert m_ok.reciprocal_rank == 1.0
    assert m_ok.keyword_coverage == 1.0

    case_ood = EvalCase(
        id="t2",
        category="unanswerable_ood",
        language="english",
        query="Can I pay tuition using Bitcoin?",
        expect_unanswerable=True,
    )
    res_ood = RetrievalResult(
        query=normalize_query(case_ood.query),
        chunks=[],
        mode="bm25_only",
        is_low_confidence=True,
    )
    m_ood = compute_case_retrieval_metrics(case_ood, res_ood, latency_ms=3.0)
    assert m_ood.ood_correct is True

    summary = summarize_eval_results("test_cfg", [m_ok, m_ood])
    assert summary.page_hit_rate == 1.0
    assert summary.mrr == 1.0
    assert summary.ood_detection_rate == 1.0
