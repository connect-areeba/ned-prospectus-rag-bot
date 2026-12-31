"""Unit tests for BM25Index lexical tokenization, persistence, and ranking."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.retrieval.bm25_index import BM25Index, tokenize_for_bm25


@pytest.mark.unit
def test_tokenize_preserves_ned_codes_and_amounts():
    tokens = tokenize_for_bm25("Category R-1(a) SF-6 section 4.4.1 fee Rs. 51,930/-")
    assert "r-1" in tokens
    assert "sf-6" in tokens
    assert "4.4.1" in tokens
    assert "51930" in tokens


@pytest.mark.unit
def test_bm25_build_save_load_and_query(tmp_path: Path):
    index_path = tmp_path / "bm25.json"
    idx = BM25Index(index_path=index_path)
    idx.build(
        ids=["c0", "c1", "c2"],
        documents=[
            "Admission Fee for locals Rs. 51,930/- and BS (CT) Rs. 56,390/-",
            "Regular Scheme R-1(a) Karachi Board seat allocation table",
            "Merit score is 40% HSC-I and 60% Entry Test score",
        ],
        metadatas=[
            {"printed_page": 93, "section": "8.1 FEE AND CHARGES"},
            {"printed_page": 73, "section": "5.1 REGULAR SCHEME"},
            {"printed_page": 71, "section": "4.4 MERIT"},
        ],
    )
    idx.save()
    assert index_path.exists()

    reloaded = BM25Index(index_path=index_path)
    assert reloaded.count() == 3

    hits = reloaded.query("Rs. 56,390 BS CT admission fee", top_k=2)
    assert len(hits) >= 1
    assert hits[0][0] == "c0"
    assert hits[0][2]["printed_page"] == 93
