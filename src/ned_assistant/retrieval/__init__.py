"""Hybrid retrieval engine combining cached dense cosine search, BM25, RRF, and reranking."""

from ned_assistant.retrieval.bm25_index import BM25Index, tokenize_for_bm25
from ned_assistant.retrieval.hybrid import HybridRetriever, RetrievalResult
from ned_assistant.retrieval.normalizer import NormalizedQuery, normalize_query
from ned_assistant.retrieval.reranker import RetrievedChunk, rerank_chunks
from ned_assistant.retrieval.vector_store import LocalVectorStore

__all__ = [
    "BM25Index",
    "HybridRetriever",
    "LocalVectorStore",
    "NormalizedQuery",
    "RetrievalResult",
    "RetrievedChunk",
    "normalize_query",
    "rerank_chunks",
    "tokenize_for_bm25",
]
