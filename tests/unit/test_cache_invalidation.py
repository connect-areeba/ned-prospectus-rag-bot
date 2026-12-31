"""Unit tests for automatic mtime-based cache invalidation in VectorStore and BM25Index."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.vector_store import LocalVectorStore


@pytest.mark.unit
def test_vector_store_reloads_when_updated_by_external_writer(tmp_path: Path):
    db_path = tmp_path / "shared_vs.db"
    reader = LocalVectorStore(db_path=db_path)
    writer = LocalVectorStore(db_path=db_path)

    writer.add(["c1"], ["Original fee Rs. 51,930"], [{"printed_page": 93}], [[1.0, 0.0]])
    docs1, _, _ = reader.query([1.0, 0.0], top_k=1)
    assert "51,930" in docs1[0]

    # External writer updates DB and bumps mtime
    writer.reset()
    writer.add(["c2"], ["Updated TIEST fee Rs. 52,770"], [{"printed_page": 93}], [[1.0, 0.0]])
    st = db_path.stat()
    os.utime(db_path, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000))

    docs2, _, _ = reader.query([1.0, 0.0], top_k=1)
    assert "52,770" in docs2[0]


@pytest.mark.unit
def test_bm25_index_reloads_when_json_updated_on_disk(tmp_path: Path):
    index_path = tmp_path / "shared_bm25.json"
    writer = BM25Index(index_path=index_path)
    writer.build(["c1"], ["Initial scholarship guide"], [{"printed_page": 95}])
    writer.save()

    reader = BM25Index(index_path=index_path)
    assert reader.query("scholarship")[0][0] == "c1"

    # External writer rebuilds index and bumps mtime
    writer.build(["c2"], ["Updated hostel accommodation guide"], [{"printed_page": 96}])
    writer.save()
    st = index_path.stat()
    os.utime(index_path, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000))

    hits = reader.query("hostel accommodation")
    assert len(hits) == 1
    assert hits[0][0] == "c2"
