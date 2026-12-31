"""End-to-end ingestion orchestrator: load, normalize tables, chunk, validate, and index."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from ned_assistant.config import Settings, get_settings
from ned_assistant.exceptions import IngestionError
from ned_assistant.ingestion.chunker import (
    chunk_document_structure_aware,
    deduplicate_chunks,
)
from ned_assistant.ingestion.loader import load_prospectus_pages
from ned_assistant.ingestion.manifest import build_manifest, save_manifest
from ned_assistant.ingestion.models import DocumentChunk, IngestionValidationReport
from ned_assistant.ingestion.tables import process_page_tables_and_text
from ned_assistant.ingestion.validator import validate_ingestion
from ned_assistant.logging_utils import get_logger
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.vector_store import LocalVectorStore

logger = get_logger("ingestion.pipeline")


def _load_embedding_cache(cache_path: Path) -> dict[str, list[float]]:
    if not cache_path.exists():
        return {}
    try:
        return json.loads(cache_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_embedding_cache(cache_path: Path, cache: dict[str, list[float]]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache), encoding="utf-8")


def embed_chunks_batched(
    chunks: list[DocumentChunk],
    settings: Settings,
    batch_size: int = 20,
    client: Any | None = None,
) -> list[list[float]]:
    """Embed chunks using Gemini embeddings with SHA-256 disk caching and backoff."""
    cache = _load_embedding_cache(settings.embeddings_cache_path)
    embeddings: list[list[float] | None] = []
    pending_indices: list[int] = []

    for idx, chunk in enumerate(chunks):
        if chunk.content_hash in cache:
            embeddings.append(cache[chunk.content_hash])
        else:
            embeddings.append(None)
            pending_indices.append(idx)

    logger.info(
        "Embedding status: total=%d cached=%d pending=%d",
        len(chunks),
        len(chunks) - len(pending_indices),
        len(pending_indices),
    )

    if pending_indices:
        if client is None:
            api_key = settings.get_api_key_or_none()
            if not api_key:
                raise IngestionError(
                    "GEMINI_API_KEY is required to compute missing dense embeddings."
                )
            from google import genai

            client = genai.Client(api_key=api_key)

        for start in range(0, len(pending_indices), batch_size):
            batch_idx = pending_indices[start : start + batch_size]
            batch_texts = [chunks[i].text for i in batch_idx]
            retries = 6
            while retries > 0:
                try:
                    res = client.models.embed_content(
                        model=settings.embed_model,
                        contents=batch_texts,
                    )
                    vectors = [emb.values for emb in res.embeddings]
                    if len(vectors) != len(batch_idx):
                        raise IngestionError("Embedding count mismatch from API.")
                    for c_idx, vec in zip(batch_idx, vectors, strict=True):
                        embeddings[c_idx] = list(vec)
                        cache[chunks[c_idx].content_hash] = list(vec)
                    _save_embedding_cache(settings.embeddings_cache_path, cache)
                    break
                except Exception as exc:
                    retries -= 1
                    if retries == 0:
                        raise IngestionError(f"Failed embedding batch: {exc}") from exc
                    err_str = str(exc)
                    delay_match = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", err_str, re.IGNORECASE)
                    if delay_match:
                        wait = min(65.0, float(delay_match.group(1)) + 2.0)
                    elif "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                        wait = 32.0
                    else:
                        wait = (6 - retries) * 3.0
                    logger.warning("Embedding batch error (%s); retrying in %.1fs", type(exc).__name__, wait)
                    time.sleep(wait)

    return [vec for vec in embeddings if vec is not None]


def run_ingestion_pipeline(
    settings: Settings | None = None,
    build_dense: bool = True,
    target_chars: int = 1600,
    overlap_chars: int = 300,
    client: Any | None = None,
) -> tuple[list[DocumentChunk], IngestionValidationReport]:
    """
    Execute full prospectus ingestion:
    1. Load pages from Vision cache and/or consolidated OCR text.
    2. Normalize tables and structured fee rows.
    3. Chunk with chapter/section/page metadata and remove duplicates.
    4. Validate extracted content against source prospectus invariants.
    5. Persist BM25 lexical index (always) and dense vector store (when enabled & API key set).
    """
    cfg = settings or get_settings()

    pages = load_prospectus_pages(
        pages_dir=cfg.pages_cache_dir,
        ocr_txt_path=cfg.ocr_txt_path,
        page_offset=cfg.page_offset,
    )
    processed_pages, table_count = process_page_tables_and_text(pages)
    raw_chunks = chunk_document_structure_aware(
        processed_pages,
        target_chars=target_chars,
        overlap_chars=overlap_chars,
        prospectus_year=cfg.prospectus_year,
    )
    chunks, dup_removed = deduplicate_chunks(raw_chunks)

    report = validate_ingestion(
        pages=processed_pages,
        chunks=chunks,
        duplicate_chunks_removed=dup_removed,
        table_sections_converted=table_count,
    )

    ids = [c.chunk_id for c in chunks]
    documents = [c.text for c in chunks]
    metadatas = [
        {
            "pdf_page": c.pdf_page,
            "printed_page": c.printed_page,
            "section": c.section,
            "chapter": c.chapter,
            "chunk_type": c.chunk_type,
            "prospectus_year": c.prospectus_year,
            "content_hash": c.content_hash,
        }
        for c in chunks
    ]

    bm25 = BM25Index(index_path=cfg.bm25_index_path)
    bm25.build(ids=ids, documents=documents, metadatas=metadatas)
    bm25.save()
    logger.info("Saved BM25 index (%d chunks) to %s", len(chunks), cfg.bm25_index_path)

    dense_built = False
    if build_dense and (client is not None or cfg.has_api_key):
        vectors = embed_chunks_batched(chunks, settings=cfg, client=client)
        store = LocalVectorStore(db_path=cfg.vector_db_path)
        store.reset()
        store.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=vectors)
        dense_built = True
        logger.info("Saved vector store (%d chunks) to %s", len(chunks), cfg.vector_db_path)
    elif build_dense:
        logger.warning(
            "Skipping dense embedding build because GEMINI_API_KEY is not configured; BM25 index is ready."
        )

    manifest = build_manifest(
        prospectus_year=cfg.prospectus_year,
        source_path=cfg.ocr_txt_path,
        embed_model=cfg.embed_model,
        page_offset=cfg.page_offset,
        page_count=report.total_pages,
        chunk_count=len(chunks),
        dense_indexed=dense_built,
    )
    save_manifest(manifest, cfg.manifest_path)

    return chunks, report
