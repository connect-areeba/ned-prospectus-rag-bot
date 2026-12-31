"""Hybrid retriever fusing dense vector similarity and BM25 lexical scores via RRF."""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field

from ned_assistant.config import Settings, get_settings
from ned_assistant.logging_utils import get_logger
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.normalizer import NormalizedQuery, normalize_query
from ned_assistant.retrieval.reranker import RetrievedChunk, rerank_chunks
from ned_assistant.retrieval.vector_store import LocalVectorStore

logger = get_logger("retrieval.hybrid")

RetrievalMode = Literal["hybrid", "bm25_only", "dense_only", "empty"]


class RetrievalResult(BaseModel):
    """Structured output of a retrieval pass with provenance and confidence signals."""

    query: NormalizedQuery
    chunks: list[RetrievedChunk] = Field(default_factory=list)
    mode: RetrievalMode = "empty"
    top_score: float = 0.0
    is_low_confidence: bool = False

    def format_context(self) -> str:
        """Render chunks in the official `[Page N, Section X]` format for prompt injection."""
        blocks = [f"{chunk.citation_header}\n{chunk.text}" for chunk in self.chunks]
        return "\n\n".join(blocks)


class HybridRetriever:
    """
    Combines dense cosine retrieval (`LocalVectorStore`) and lexical retrieval (`BM25Index`)
    using Reciprocal Rank Fusion (RRF) and deterministic metadata/code-aware reranking.
    Gracefully falls back to BM25-only when embeddings are unavailable or offline.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        vector_store: LocalVectorStore | None = None,
        bm25_index: BM25Index | None = None,
        embed_fn: Callable[[str], list[float]] | None = None,
        rrf_k: int = 60,
    ) -> None:
        self.settings = settings or get_settings()
        self.vector_store = vector_store or LocalVectorStore(db_path=self.settings.vector_db_path)
        self.bm25_index = bm25_index or BM25Index(index_path=self.settings.bm25_index_path)
        self._embed_fn = embed_fn
        self._genai_client = None
        self.rrf_k = rrf_k

    def _default_embed(self, text: str) -> list[float]:
        api_key = self.settings.get_api_key_or_none()
        if not api_key:
            raise RuntimeError("No GEMINI_API_KEY configured for query embedding.")
        if self._genai_client is None:
            from google import genai

            self._genai_client = genai.Client(api_key=api_key)
        res = self._genai_client.models.embed_content(
            model=self.settings.embed_model,
            contents=text,
        )
        return list(res.embeddings[0].values)

    def _embed_query(self, text: str) -> list[float] | None:
        fn = self._embed_fn or self._default_embed
        try:
            return fn(text)
        except Exception as exc:
            logger.warning("Query embedding unavailable (%s); falling back to BM25.", exc)
            return None

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        use_dense: bool = True,
        use_bm25: bool = True,
        use_rerank: bool = True,
    ) -> RetrievalResult:
        """Execute hybrid retrieval, RRF fusion, reranking, and confidence checks."""
        k = top_k or self.settings.top_k
        norm_query = normalize_query(query)
        candidate_pool_size = max(k * 4, 15)

        dense_hits: list[tuple[str, str, dict, float]] = []
        if use_dense and self.vector_store.count() > 0:
            q_vec = self._embed_query(norm_query.expanded)
            if q_vec is not None:
                dense_hits = self.vector_store.query_with_ids(q_vec, top_k=candidate_pool_size)

        bm25_hits: list[tuple[str, str, dict, float]] = []
        if use_bm25 and self.bm25_index.count() > 0:
            bm25_hits = self.bm25_index.query(norm_query.expanded, top_k=candidate_pool_size)

        if dense_hits and bm25_hits:
            mode: RetrievalMode = "hybrid"
        elif dense_hits:
            mode = "dense_only"
        elif bm25_hits:
            mode = "bm25_only"
        else:
            return RetrievalResult(
                query=norm_query,
                chunks=[],
                mode="empty",
                top_score=0.0,
                is_low_confidence=True,
            )

        # Normalize raw BM25 scores into [0, 1] for interpretable metadata
        max_bm25 = max((s for _, _, _, s in bm25_hits), default=1.0) or 1.0
        dense_weight = self.settings.hybrid_dense_weight
        bm25_weight = self.settings.hybrid_bm25_weight

        fused: dict[str, dict] = {}
        for rank, (cid, doc, meta, score) in enumerate(dense_hits, start=1):
            rrf_contrib = dense_weight / (self.rrf_k + rank)
            fused[cid] = {
                "chunk_id": cid,
                "text": doc,
                "meta": meta,
                "rrf": rrf_contrib,
                "dense_score": float(score),
                "bm25_score": 0.0,
            }

        for rank, (cid, doc, meta, score) in enumerate(bm25_hits, start=1):
            rrf_contrib = bm25_weight / (self.rrf_k + rank)
            norm_bm25 = float(score) / max_bm25
            if cid in fused:
                fused[cid]["rrf"] += rrf_contrib
                fused[cid]["bm25_score"] = norm_bm25
            else:
                fused[cid] = {
                    "chunk_id": cid,
                    "text": doc,
                    "meta": meta,
                    "rrf": rrf_contrib,
                    "dense_score": 0.0,
                    "bm25_score": norm_bm25,
                }

        # Rescale RRF scores into a clean [0, 1] range relative to theoretical max
        max_possible_rrf = (
            (dense_weight if dense_hits else 0.0) + (bm25_weight if bm25_hits else 0.0)
        ) / (self.rrf_k + 1)
        scale = 1.0 / max_possible_rrf if max_possible_rrf > 0 else 1.0

        candidates: list[RetrievedChunk] = []
        for entry in fused.values():
            meta = entry["meta"]
            pdf_page = int(meta.get("pdf_page", meta.get("page", 1)))
            printed_page = int(meta.get("printed_page", pdf_page))
            fused_score = round(entry["rrf"] * scale, 6)
            candidates.append(
                RetrievedChunk(
                    chunk_id=entry["chunk_id"],
                    text=entry["text"],
                    pdf_page=pdf_page,
                    printed_page=printed_page,
                    section=str(meta.get("section", "General Prospectus Information")),
                    chapter=str(meta.get("chapter", "General")),
                    prospectus_year=str(
                        meta.get("prospectus_year", self.settings.prospectus_year)
                    ),
                    score=fused_score,
                    dense_score=round(entry["dense_score"], 6),
                    bm25_score=round(entry["bm25_score"], 6),
                    rerank_score=fused_score,
                    metadata=meta,
                )
            )

        candidates.sort(key=lambda c: c.score, reverse=True)
        final_chunks = (
            rerank_chunks(norm_query, candidates, top_k=k) if use_rerank else candidates[:k]
        )

        top_score = final_chunks[0].rerank_score if final_chunks else 0.0
        # Low confidence if explicitly out-of-domain or weak lexical+dense signal
        best_signal = max(
            (max(c.dense_score, c.bm25_score) for c in final_chunks),
            default=0.0,
        )
        is_low_confidence = (
            norm_query.is_likely_out_of_domain
            or not final_chunks
            or (mode == "dense_only" and best_signal < 0.45)
            or top_score < self.settings.min_retrieval_score
        )

        return RetrievalResult(
            query=norm_query,
            chunks=final_chunks,
            mode=mode,
            top_score=top_score,
            is_low_confidence=is_low_confidence,
        )
