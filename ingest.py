"""
ingest.py - Backward-compatible CLI entrypoint for NED Prospectus ingestion.
Delegates to src/ned_assistant/ingestion/pipeline.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure src/ is importable when invoked directly via `python ingest.py`
_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.config import get_settings  # noqa: E402
from ned_assistant.ingestion.pipeline import run_ingestion_pipeline  # noqa: E402
from ned_assistant.ingestion.tables import (  # noqa: E402, F401
    parse_markdown_table_to_rows,
    process_page_tables_and_text,
)


def build_index(build_dense: bool = True) -> None:
    """Run the full prospectus ingestion and indexing pipeline."""
    settings = get_settings()
    chunks, report = run_ingestion_pipeline(settings=settings, build_dense=build_dense)
    print(f"Pages processed: {report.total_pages}")
    print(f"Chunks indexed: {len(chunks)} (duplicates removed: {report.duplicate_chunks_removed})")
    print(f"Table sections converted: {report.table_sections_converted}")
    print(f"Garbled pages detected: {report.garbled_pages}")
    print(f"Validation passed: {report.passed}")
    if report.missing_critical_markers:
        print(f"Missing critical markers: {report.missing_critical_markers}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build NED Prospectus hybrid search index.")
    parser.add_argument(
        "--bm25-only",
        action="store_true",
        help="Build only the local BM25 lexical index without calling Gemini embeddings.",
    )
    args = parser.parse_args()
    build_index(build_dense=not args.bm25_only)
