"""Held-out evaluation regression test verifying generalization on unseen 24-case dataset."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.evaluation.runner import run_retrieval_benchmark
from ned_assistant.ingestion.pipeline import run_ingestion_pipeline

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.regression
def test_held_out_dataset_generalization(tmp_path: Path):
    """Verify upgraded bilingual BM25+rerank generalizes cleanly on unseen held-out cases."""
    settings = Settings(
        _env_file=None,
        ocr_txt_path=REPO_ROOT / "data" / "UGProspectus2025_ocr.txt",
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
        cache_dir=REPO_ROOT / ".cache",
    )
    _, report = run_ingestion_pipeline(settings=settings, build_dense=False)
    assert report.passed is True

    summaries = run_retrieval_benchmark(
        dataset_path=REPO_ROOT / "eval" / "held_out_dataset.json",
        output_dir=None,
        settings=settings,
        top_k=5,
        include_dense=False,
    )
    baseline = summaries["baseline_raw_bm25"]
    upgraded = summaries["upgraded_bilingual_bm25_rerank"]

    assert upgraded.total_cases == 24
    assert upgraded.page_hit_rate >= baseline.page_hit_rate
    assert upgraded.roman_urdu_page_hit_rate >= baseline.roman_urdu_page_hit_rate
    assert upgraded.ood_detection_rate == 1.0
    assert upgraded.ambiguity_detection_rate == 1.0
