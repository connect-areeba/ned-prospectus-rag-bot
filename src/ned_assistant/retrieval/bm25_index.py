"""Persistent BM25 lexical index for exact code, fee, and keyword matching."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi

# Tokenize while preserving NED codes such as R-1(a), SF-6, 4.4.1, Rs. 51,930
_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[\-./][a-z0-9]+)*")


def tokenize_for_bm25(text: str) -> list[str]:
    """Lowercase tokenizer preserving section numbers, category codes, and numbers."""
    lowered = text.lower().replace(",", "")
    tokens = _TOKEN_RE.findall(lowered)
    # Also emit sub-parts of hyphenated codes like r-1 -> r, 1 for recall
    expanded: list[str] = []
    for tok in tokens:
        expanded.append(tok)
        if "-" in tok:
            expanded.extend(part for part in tok.split("-") if part)
    return expanded


class BM25Index:
    """Disk-persisted BM25Okapi lexical retriever."""

    def __init__(self, index_path: str | Path = Path("chroma_db") / "bm25_index.json") -> None:
        self.index_path = Path(index_path)
        self._ids: list[str] = []
        self._docs: list[str] = []
        self._metas: list[dict[str, Any]] = []
        self._bm25: BM25Okapi | None = None
        self._loaded_mtime_ns: int = 0
        if self.index_path.exists():
            self.load()

    def _refresh_if_modified(self) -> None:
        if not self.index_path.exists():
            return
        current_mtime = self.index_path.stat().st_mtime_ns
        if current_mtime != self._loaded_mtime_ns:
            self.load()

    def count(self) -> int:
        return len(self._docs)

    def build(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict[str, Any]],
    ) -> None:
        self._ids = list(ids)
        self._docs = list(documents)
        self._metas = list(metadatas)
        tokenized = [
            tokenize_for_bm25(f"{meta.get('section', '')} {doc}")
            for doc, meta in zip(self._docs, self._metas, strict=True)
        ]
        self._bm25 = BM25Okapi(tokenized) if tokenized else None

    def save(self) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "ids": self._ids,
            "documents": self._docs,
            "metadatas": self._metas,
        }
        self.index_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        self._loaded_mtime_ns = self.index_path.stat().st_mtime_ns

    def load(self) -> None:
        if not self.index_path.exists():
            return
        payload = json.loads(self.index_path.read_text(encoding="utf-8"))
        self.build(
            ids=payload.get("ids", []),
            documents=payload.get("documents", []),
            metadatas=payload.get("metadatas", []),
        )
        self._loaded_mtime_ns = self.index_path.stat().st_mtime_ns

    def query(
        self,
        query_text: str,
        top_k: int = 5,
    ) -> list[tuple[str, str, dict[str, Any], float]]:
        self._refresh_if_modified()
        if self._bm25 is None or not self._docs:
            return []

        tokens = tokenize_for_bm25(query_text)
        if not tokens:
            return []

        scores = self._bm25.get_scores(tokens)
        query_set = set(tokens)
        scored_indices: list[tuple[int, float]] = []
        for idx, raw_score in enumerate(scores):
            score = float(raw_score)
            if score <= 0.0:
                # Handle small-corpus IDF=0 edge case when exact token overlap exists
                doc_tokens = set(
                    tokenize_for_bm25(f"{self._metas[idx].get('section', '')} {self._docs[idx]}")
                )
                overlap = len(query_set & doc_tokens)
                if overlap > 0:
                    score = overlap / max(len(query_set), 1) * 0.1
            if score > 0.0:
                scored_indices.append((idx, score))

        scored_indices.sort(key=lambda item: item[1], reverse=True)
        return [
            (self._ids[idx], self._docs[idx], self._metas[idx], score)
            for idx, score in scored_indices[:top_k]
        ]
