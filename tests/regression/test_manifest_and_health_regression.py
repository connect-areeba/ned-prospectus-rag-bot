"""Regression tests for index manifest freshness and system health state transitions."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.health import check_system_health
from ned_assistant.ingestion.pipeline import run_ingestion_pipeline

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.regression
def test_ingestion_writes_fresh_manifest_and_health_reports_ready(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    settings = Settings(
        _env_file=None,
        ocr_txt_path=REPO_ROOT / "data" / "UGProspectus2025_ocr.txt",
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
        cache_dir=REPO_ROOT / ".cache",
    )

    # Before indexing: unindexed
    assert check_system_health(settings).status == "unindexed"

    # After offline BM25 indexing: degraded (ready offline) and manifest fresh
    chunks, report = run_ingestion_pipeline(settings=settings, build_dense=False)
    assert report.passed is True
    assert settings.manifest_path.exists()

    health = check_system_health(settings)
    assert health.status == "degraded"
    assert health.bm25_chunks == len(chunks)
    assert health.manifest_fresh is True
    assert health.manifest_warnings == []
