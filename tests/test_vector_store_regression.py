"""Non-intrusive regression tests for original vector_store.LocalVectorStore."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vector_store import LocalVectorStore

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sample_chunks.json"


def test_local_vector_store_add_query_and_reset(tmp_path: Path):
    records = json.loads(FIXTURES.read_text(encoding="utf-8"))
    store = LocalVectorStore(db_path=str(tmp_path / "vector_store.db"))

    assert store.query([1.0, 0.0, 0.0], top_k=2) == ([], [], [])

    store.add(
        ids=[r["id"] for r in records],
        documents=[r["document"] for r in records],
        metadatas=[r["metadata"] for r in records],
        embeddings=[r["embedding"] for r in records],
    )

    docs, metas, scores = store.query([0.95, 0.05, 0.0], top_k=2)
    assert len(docs) == 2
    assert "51,930" in docs[0]
    assert metas[0]["printed_page"] == 93
    assert scores[0] > scores[1]
    assert scores[0] == pytest.approx(0.9986, abs=1e-3)

    store.reset()
    assert store.query([1.0, 0.0, 0.0], top_k=2) == ([], [], [])
