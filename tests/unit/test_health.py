"""Unit tests for startup health diagnostics."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.health import check_system_health
from ned_assistant.ingestion.manifest import build_manifest, save_manifest
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.vector_store import LocalVectorStore


@pytest.mark.unit
def test_check_system_health_states(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    ocr = tmp_path / "ocr.txt"
    ocr.write_text("Prospectus 2025", encoding="utf-8")

    # 1. Unindexed state
    s_empty = Settings(
        _env_file=None,
        ocr_txt_path=ocr,
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
    )
    h_empty = check_system_health(s_empty)
    assert h_empty.status == "unindexed"
    assert h_empty.manifest_fresh is False

    # 2. Degraded (BM25 only, no API key)
    bm25 = BM25Index(index_path=s_empty.bm25_index_path)
    bm25.build(["c1"], ["Fee text"], [{"printed_page": 93}])
    bm25.save()
    h_deg = check_system_health(s_empty)
    assert h_deg.status == "degraded"
    assert h_deg.bm25_chunks == 1

    # 3. Healthy (BM25 + vector + API key + fresh manifest)
    vs = LocalVectorStore(db_path=s_empty.vector_db_path)
    vs.add(["c1"], ["Fee text"], [{"printed_page": 93}], [[1.0, 0.0]])
    manifest = build_manifest("2025", ocr, s_empty.embed_model, 7, 1, 1, True)
    save_manifest(manifest, s_empty.manifest_path)

    s_healthy = Settings(
        _env_file=None,
        GEMINI_API_KEY="AIzaFakeHealthCheckKey12345678901234",
        ocr_txt_path=ocr,
        bm25_index_path=s_empty.bm25_index_path,
        vector_db_path=s_empty.vector_db_path,
    )
    h_ok = check_system_health(s_healthy)
    assert h_ok.status == "healthy"
    assert h_ok.manifest_fresh is True
    assert h_ok.vector_chunks == 1
