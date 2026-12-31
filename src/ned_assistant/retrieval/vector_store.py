"""Cached SQLite + NumPy persistent vector store for fast cosine similarity search."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np


class LocalVectorStore:
    """
    Persistent SQLite vector store with in-memory normalized matrix caching.
    Avoids re-parsing JSON embeddings from disk on every query while staying
    synchronized whenever chunks are added or reset.
    """

    def __init__(self, db_path: str | Path = Path("chroma_db") / "vector_store.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        self._cache_loaded = False
        self._loaded_mtime_ns: int = 0
        self._ids: list[str] = []
        self._docs: list[str] = []
        self._metas: list[dict[str, Any]] = []
        self._norm_matrix: np.ndarray | None = None

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    document TEXT,
                    metadata TEXT,
                    embedding TEXT
                )
                """
            )
            conn.commit()

    def _invalidate_cache(self) -> None:
        self._cache_loaded = False
        self._ids = []
        self._docs = []
        self._metas = []
        self._norm_matrix = None

    def _current_mtime_ns(self) -> int:
        return self.db_path.stat().st_mtime_ns if self.db_path.exists() else 0

    def _ensure_cache(self) -> None:
        current_mtime = self._current_mtime_ns()
        if self._cache_loaded and current_mtime == self._loaded_mtime_ns:
            return
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT id, document, metadata, embedding FROM chunks ORDER BY rowid"
            ).fetchall()

        self._ids = []
        self._docs = []
        self._metas = []
        vectors: list[list[float]] = []

        for cid, doc, meta_json, emb_json in rows:
            self._ids.append(cid)
            self._docs.append(doc)
            self._metas.append(json.loads(meta_json))
            vectors.append(json.loads(emb_json))

        if vectors:
            mat = np.array(vectors, dtype=np.float32)
            norms = np.linalg.norm(mat, axis=1, keepdims=True)
            norms[norms == 0] = 1e-10
            self._norm_matrix = mat / norms
        else:
            self._norm_matrix = None

        self._loaded_mtime_ns = current_mtime
        self._cache_loaded = True

    def count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()
            return int(row[0]) if row else 0

    def reset(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM chunks")
            conn.commit()
        self._invalidate_cache()

    def add(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict[str, Any]],
        embeddings: list[list[float]],
    ) -> None:
        records = [
            (cid, doc, json.dumps(meta), json.dumps(emb))
            for cid, doc, meta, emb in zip(ids, documents, metadatas, embeddings, strict=True)
        ]
        with sqlite3.connect(self.db_path) as conn:
            conn.executemany("INSERT OR REPLACE INTO chunks VALUES (?, ?, ?, ?)", records)
            conn.commit()
        self._invalidate_cache()

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> tuple[list[str], list[dict[str, Any]], list[float]]:
        self._ensure_cache()
        if self._norm_matrix is None or not self._docs:
            return [], [], []

        q_vec = np.array(query_embedding, dtype=np.float32)
        q_norm = float(np.linalg.norm(q_vec))
        if q_norm > 0:
            q_vec = q_vec / q_norm

        similarities = np.dot(self._norm_matrix, q_vec)
        k = min(top_k, len(self._docs))
        top_indices = np.argsort(similarities)[::-1][:k]

        ret_docs = [self._docs[int(i)] for i in top_indices]
        ret_metas = [self._metas[int(i)] for i in top_indices]
        ret_scores = [float(similarities[int(i)]) for i in top_indices]
        return ret_docs, ret_metas, ret_scores

    def query_with_ids(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[tuple[str, str, dict[str, Any], float]]:
        self._ensure_cache()
        if self._norm_matrix is None or not self._docs:
            return []

        q_vec = np.array(query_embedding, dtype=np.float32)
        q_norm = float(np.linalg.norm(q_vec))
        if q_norm > 0:
            q_vec = q_vec / q_norm

        similarities = np.dot(self._norm_matrix, q_vec)
        k = min(top_k, len(self._docs))
        top_indices = np.argsort(similarities)[::-1][:k]

        return [
            (
                self._ids[int(i)],
                self._docs[int(i)],
                self._metas[int(i)],
                float(similarities[int(i)]),
            )
            for i in top_indices
        ]
