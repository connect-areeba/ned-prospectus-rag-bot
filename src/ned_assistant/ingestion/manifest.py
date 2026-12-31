"""Document version management and index freshness manifest (`index_manifest.json`)."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel


class IndexManifest(BaseModel):
    """Metadata fingerprint of the built prospectus index for version and staleness checks."""

    prospectus_year: str
    source_file: str
    source_sha256: str
    embed_model: str
    page_offset: int
    page_count: int
    chunk_count: int
    dense_indexed: bool
    built_at_utc: str


def compute_file_sha256(path: Path) -> str:
    """Return SHA-256 hex digest of a file, or empty string if missing."""
    if not path.exists():
        return ""
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def build_manifest(
    prospectus_year: str,
    source_path: Path,
    embed_model: str,
    page_offset: int,
    page_count: int,
    chunk_count: int,
    dense_indexed: bool,
) -> IndexManifest:
    """Construct a fresh IndexManifest from current ingestion outputs."""
    return IndexManifest(
        prospectus_year=prospectus_year,
        source_file=source_path.name,
        source_sha256=compute_file_sha256(source_path),
        embed_model=embed_model,
        page_offset=page_offset,
        page_count=page_count,
        chunk_count=chunk_count,
        dense_indexed=dense_indexed,
        built_at_utc=datetime.now(UTC).isoformat(),
    )


def save_manifest(manifest: IndexManifest, path: Path) -> None:
    """Persist IndexManifest to disk as formatted JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")


def load_manifest(path: Path) -> IndexManifest | None:
    """Load IndexManifest if present and valid; return None otherwise."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return IndexManifest(**data)
    except Exception:
        return None


def check_manifest_freshness(
    manifest: IndexManifest | None,
    source_path: Path,
    embed_model: str,
    prospectus_year: str,
) -> tuple[bool, list[str]]:
    """
    Compare a persisted manifest against current source file and config.
    Returns `(is_fresh, reasons)`.
    """
    if manifest is None:
        return False, ["manifest_missing"]

    reasons: list[str] = []
    if manifest.prospectus_year != prospectus_year:
        reasons.append(f"prospectus_year_changed:{manifest.prospectus_year}->{prospectus_year}")
    if manifest.embed_model != embed_model:
        reasons.append(f"embed_model_changed:{manifest.embed_model}->{embed_model}")
    current_hash = compute_file_sha256(source_path)
    if current_hash and manifest.source_sha256 != current_hash:
        reasons.append("source_file_modified")

    return len(reasons) == 0, reasons
