"""Unit tests for cached LocalVectorStore."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.retrieval.vector_store import LocalVectorStore


@pytest.mark.unit
def test_vector_store_add_query_and_cache_invalidation(tmp_path: Path):
    store = LocalVectorStore(db_path=tmp_path / "vs.db")
    assert store.count() == 0
    assert store.query([1.0, 0.0], top_k=3) == ([], [], [])

    store.add(
        ids=["a", "b"],
        documents=["First doc", "Second doc"],
        metadatas=[{"printed_page": 10}, {"printed_page": 20}],
        embeddings=[[1.0, 0.0], [0.0, 1.0]],
    )
    assert store.count() == 2

    hits = store.query_with_ids([0.9, 0.1], top_k=2)
    assert hits[0][0] == "a"
    assert hits[0][1] == "First doc"
    assert hits[0][3] > hits[1][3]

    # Add a third vector and confirm cache invalidates cleanly
    store.add(
        ids=["c"],
        documents=["Third doc"],
        metadatas=[{"printed_page": 30}],
        embeddings=[[0.0, 1.0]],
    )
    assert store.count() == 3

    store.reset()
    assert store.count() == 0
    assert store.query([1.0, 0.0], top_k=2) == ([], [], [])
