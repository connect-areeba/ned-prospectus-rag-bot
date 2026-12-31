"""Unit tests for ingestion pipeline embedding cache, 429 retry handling, and dense indexing."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from ned_assistant.config import Settings
from ned_assistant.exceptions import IngestionError
from ned_assistant.ingestion.models import DocumentChunk
from ned_assistant.ingestion.pipeline import (
    _load_embedding_cache,
    _save_embedding_cache,
    embed_chunks_batched,
    run_ingestion_pipeline,
)


class _FakeEmbedClient:
    def __init__(self, fail_once_429: bool = False, mismatch: bool = False) -> None:
        self.fail_once_429 = fail_once_429
        self.mismatch = mismatch
        self.calls = 0
        self.models = self

    def embed_content(self, model: str, contents: list[str]):
        self.calls += 1
        if self.fail_once_429 and self.calls == 1:
            raise RuntimeError("429 RESOURCE_EXHAUSTED: Please retry in 2.5s")
        count = len(contents) - 1 if self.mismatch else len(contents)
        return SimpleNamespace(
            embeddings=[SimpleNamespace(values=[1.0, 0.0, 0.5]) for _ in range(max(count, 0))]
        )


@pytest.mark.unit
def test_embedding_cache_handles_missing_and_corrupt_files(tmp_path: Path):
    cache_path = tmp_path / "embeddings_cache.json"
    assert _load_embedding_cache(cache_path) == {}

    cache_path.write_text("{corrupt json", encoding="utf-8")
    assert _load_embedding_cache(cache_path) == {}

    _save_embedding_cache(cache_path, {"h1": [0.1, 0.2]})
    assert _load_embedding_cache(cache_path) == {"h1": [0.1, 0.2]}


@pytest.mark.unit
def test_embed_chunks_batched_uses_cache_and_recovers_from_429(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("ned_assistant.ingestion.pipeline.time.sleep", lambda _: None)
    settings = Settings(_env_file=None, cache_dir=tmp_path)
    _save_embedding_cache(settings.embeddings_cache_path, {"hash_cached": [0.5, 0.5, 0.5]})

    chunks = [
        DocumentChunk(
            chunk_id="c0",
            text="Cached chunk text",
            pdf_page=10,
            printed_page=3,
            content_hash="hash_cached",
        ),
        DocumentChunk(
            chunk_id="c1",
            text="Uncached chunk text",
            pdf_page=11,
            printed_page=4,
            content_hash="hash_new",
        ),
    ]
    fake_client = _FakeEmbedClient(fail_once_429=True)
    vectors = embed_chunks_batched(chunks, settings=settings, batch_size=5, client=fake_client)
    assert len(vectors) == 2
    assert vectors[0] == [0.5, 0.5, 0.5]
    assert vectors[1] == [1.0, 0.0, 0.5]
    assert fake_client.calls == 2


@pytest.mark.unit
def test_embed_chunks_batched_raises_on_missing_key_or_mismatch(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("ned_assistant.ingestion.pipeline.time.sleep", lambda _: None)
    settings = Settings(_env_file=None, cache_dir=tmp_path)
    chunks = [
        DocumentChunk(
            chunk_id="c0",
            text="Needs embedding",
            pdf_page=10,
            printed_page=3,
            content_hash="h_missing",
        )
    ]
    with pytest.raises(IngestionError):
        embed_chunks_batched(chunks, settings=settings, client=None)

    with pytest.raises(IngestionError):
        embed_chunks_batched(chunks, settings=settings, client=_FakeEmbedClient(mismatch=True))


@pytest.mark.unit
def test_run_ingestion_pipeline_dense_with_mock_client_and_skip_without_key(
    tmp_path: Path, monkeypatch
):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    ocr_txt = tmp_path / "ocr.txt"
    ocr_txt.write_text(
        "===== PAGE 76 =====\n4.1 GENERAL GUIDANCE\nOnline application fee Rs. 5,000/-.\n"
        "===== PAGE 77 =====\n4.2 ELIGIBILITY CONDITIONS\nMinimum 60% marks in HSC.\n"
        "===== PAGE 78 =====\n4.3 EQUIVALENCE OF FOREIGN EXAMINATIONS\nMERIT score 40% + 60%.\n"
        "===== PAGE 100 =====\n8.1 FEE AND CHARGES\nLocals Rs. 51,930/- BS (CT) Rs. 56,390/- TIEST.\n"
        "===== PAGE 101 =====\n8.6 FEE REFUND POLICY\nSelf finance refund rules.\n",
        encoding="utf-8",
    )
    settings = Settings(
        _env_file=None,
        ocr_txt_path=ocr_txt,
        cache_dir=tmp_path / "cache",
        bm25_index_path=tmp_path / "bm25.json",
        vector_db_path=tmp_path / "vs.db",
    )

    # Without API key and without client: skips dense cleanly
    chunks_no_key, _ = run_ingestion_pipeline(settings=settings, build_dense=True, client=None)
    assert len(chunks_no_key) >= 5

    # With mock client: populates dense SQLite vector store
    chunks_dense, _ = run_ingestion_pipeline(
        settings=settings, build_dense=True, client=_FakeEmbedClient()
    )
    assert len(chunks_dense) >= 5
    assert settings.vector_db_path.exists()
