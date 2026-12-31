"""Startup health diagnostics and CLI probe (`python -m ned_assistant.health`)."""

from __future__ import annotations

import sys
import time
from typing import Literal

from pydantic import BaseModel, Field

from ned_assistant.config import Settings, get_settings
from ned_assistant.ingestion.manifest import check_manifest_freshness, load_manifest
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.vector_store import LocalVectorStore

HealthStatus = Literal["healthy", "degraded", "unindexed"]


class SystemHealth(BaseModel):
    """Structured readiness report for UI status indicators and deployment healthchecks."""

    status: HealthStatus
    prospectus_year: str
    bm25_chunks: int
    vector_chunks: int
    api_key_configured: bool
    manifest_fresh: bool
    manifest_warnings: list[str] = Field(default_factory=list)
    check_latency_ms: float = 0.0


def check_system_health(settings: Settings | None = None) -> SystemHealth:
    """Inspect local indexes, manifest freshness, and API key availability without network calls."""
    t0 = time.perf_counter()
    cfg = settings or get_settings()

    bm25_count = BM25Index(index_path=cfg.bm25_index_path).count()
    vector_count = LocalVectorStore(db_path=cfg.vector_db_path).count() if cfg.vector_db_path.exists() else 0
    manifest = load_manifest(cfg.manifest_path)
    manifest_fresh, manifest_warnings = check_manifest_freshness(
        manifest=manifest,
        source_path=cfg.ocr_txt_path,
        embed_model=cfg.embed_model,
        prospectus_year=cfg.prospectus_year,
    )

    if bm25_count == 0 and vector_count == 0:
        status: HealthStatus = "unindexed"
    elif bm25_count > 0 and vector_count > 0 and cfg.has_api_key:
        status = "healthy"
    else:
        status = "degraded"

    return SystemHealth(
        status=status,
        prospectus_year=cfg.prospectus_year,
        bm25_chunks=bm25_count,
        vector_chunks=vector_count,
        api_key_configured=cfg.has_api_key,
        manifest_fresh=manifest_fresh,
        manifest_warnings=manifest_warnings,
        check_latency_ms=round((time.perf_counter() - t0) * 1000, 2),
    )


if __name__ == "__main__":
    report = check_system_health()
    print(report.model_dump_json(indent=2))
    sys.exit(0 if report.status != "unindexed" else 1)
