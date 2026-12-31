"""Unit tests for remaining edge paths across bilingual, ingestion, retrieval, and logging."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from ned_assistant.bilingual.language import detect_language
from ned_assistant.config import Settings
from ned_assistant.exceptions import IngestionError
from ned_assistant.ingestion.loader import (
    is_page_garbled,
    load_pages_from_cache,
    load_prospectus_pages,
)
from ned_assistant.ingestion.tables import parse_markdown_table_to_rows
from ned_assistant.logging_utils import SecretRedactingFilter
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.hybrid import HybridRetriever
from ned_assistant.retrieval.normalizer import normalize_query
from ned_assistant.retrieval.reranker import rerank_chunks
from ned_assistant.retrieval.vector_store import LocalVectorStore


@pytest.mark.unit
def test_bilingual_urdu_script_and_short_roman_urdu():
    assert detect_language("داخلہ کی فیس کتنی ہے؟").language == "roman_urdu"
    assert detect_language("What is داخلہ fee?").language == "mixed"
    assert detect_language("fees kitni").language == "roman_urdu"
    assert detect_language("12345").language == "english"


@pytest.mark.unit
def test_loader_and_table_edge_cases(tmp_path: Path):
    assert is_page_garbled("") is False
    assert is_page_garbled("short") is False

    # Corrupt and empty cache files are skipped cleanly
    cache_dir = tmp_path / "pages"
    cache_dir.mkdir()
    (cache_dir / "page_1.json").write_text("{bad json", encoding="utf-8")
    (cache_dir / "page_2.json").write_text('{"pdf_page": 2, "text": "   "}', encoding="utf-8")
    assert load_pages_from_cache(cache_dir) == {}

    with pytest.raises(IngestionError):
        load_prospectus_pages(pages_dir=tmp_path / "nope", ocr_txt_path=tmp_path / "nope.txt")

    assert parse_markdown_table_to_rows([]) == ([], None)
    rows, headers = parse_markdown_table_to_rows(["just plain text line"])
    assert rows == ["just plain text line"]
    assert headers is None


@pytest.mark.unit
def test_hybrid_empty_and_dense_only_and_logging_dict_args(tmp_path: Path):
    settings = Settings(_env_file=None)
    vs = LocalVectorStore(db_path=tmp_path / "vs.db")
    bm25 = BM25Index(index_path=tmp_path / "bm25.json")

    assert bm25.query("anything") == []
    assert rerank_chunks(normalize_query("test"), []) == []

    retriever = HybridRetriever(settings=settings, vector_store=vs, bm25_index=bm25)
    empty = retriever.retrieve("fee?")
    assert empty.mode == "empty"
    assert empty.is_low_confidence is True

    # Dense-only low-confidence check
    vs.add(["c1"], ["Some unrelated text"], [{"pdf_page": 10, "printed_page": 3}], [[0.0, 1.0]])
    dense_only = HybridRetriever(
        settings=settings,
        vector_store=vs,
        bm25_index=bm25,
        embed_fn=lambda _: [1.0, 0.0],
    ).retrieve("fee?", use_bm25=False)
    assert dense_only.mode == "dense_only"
    assert dense_only.is_low_confidence is True

    # SecretRedactingFilter handles dict args
    filt = SecretRedactingFilter()
    rec = logging.LogRecord(
        name="ned_assistant.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="CNIC %(cnic)s",
        args=({"cnic": "42101-1234567-1"},),
        exc_info=None,
    )
    filt.filter(rec)
    assert "[REDACTED_CNIC]" in rec.getMessage()
