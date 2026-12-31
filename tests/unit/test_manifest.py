"""Unit tests for document version management and index manifest freshness checks."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.ingestion.manifest import (
    build_manifest,
    check_manifest_freshness,
    compute_file_sha256,
    load_manifest,
    save_manifest,
)


@pytest.mark.unit
def test_manifest_roundtrip_and_freshness_detection(tmp_path: Path):
    source = tmp_path / "prospectus.txt"
    source.write_text("NED Prospectus 2025 v1", encoding="utf-8")
    manifest_path = tmp_path / "index_manifest.json"

    assert load_manifest(manifest_path) is None
    assert compute_file_sha256(tmp_path / "missing.txt") == ""

    manifest = build_manifest(
        prospectus_year="2025",
        source_path=source,
        embed_model="gemini-embedding-001",
        page_offset=7,
        page_count=122,
        chunk_count=313,
        dense_indexed=True,
    )
    save_manifest(manifest, manifest_path)
    loaded = load_manifest(manifest_path)
    assert loaded is not None
    assert loaded.chunk_count == 313

    fresh, reasons = check_manifest_freshness(loaded, source, "gemini-embedding-001", "2025")
    assert fresh is True
    assert reasons == []

    # Modifying source file or changing model/year triggers staleness
    source.write_text("NED Prospectus 2025 v2 updated", encoding="utf-8")
    fresh2, reasons2 = check_manifest_freshness(loaded, source, "gemini-embedding-2", "2026")
    assert fresh2 is False
    assert "source_file_modified" in reasons2
    assert any("embed_model_changed" in r for r in reasons2)
    assert any("prospectus_year_changed" in r for r in reasons2)
