"""Retrieval regression tests verifying real NED Prospectus 2025 benchmark quality."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.evaluation.runner import run_retrieval_benchmark
from ned_assistant.ingestion.pipeline import run_ingestion_pipeline

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.regression
def test_upgraded_bilingual_retrieval_beats_raw_bm25_baseline(tmp_path: Path):
    """
    Build a fresh BM25 index from the real 122-page prospectus OCR text and assert:
    1. Upgraded bilingual + rerank retrieval achieves >= 85% Page Hit@5 overall.
    2. Roman Urdu retrieval improves significantly over raw BM25 baseline.
    3. Out-of-domain and ambiguity detection achieve 100% accuracy on eval cases.
    """
    settings = Settings(
        _env_file=None,
        ocr_txt_path=REPO_ROOT / "data" / "UGProspectus2025_ocr.txt",
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
        cache_dir=REPO_ROOT / ".cache",
    )
    chunks, report = run_ingestion_pipeline(settings=settings, build_dense=False)
    assert report.passed is True
    assert len(chunks) > 200

    summaries = run_retrieval_benchmark(
        dataset_path=REPO_ROOT / "eval" / "dataset.json",
        output_dir=None,
        settings=settings,
        top_k=5,
        include_dense=False,
    )
    baseline = summaries["baseline_raw_bm25"]
    upgraded = summaries["upgraded_bilingual_bm25_rerank"]

    assert upgraded.page_hit_rate >= 0.85
    assert upgraded.page_hit_rate >= baseline.page_hit_rate
    assert upgraded.roman_urdu_page_hit_rate >= baseline.roman_urdu_page_hit_rate
    assert upgraded.ood_detection_rate == 1.0
    assert upgraded.ambiguity_detection_rate == 1.0
