"""Unit tests for QA engine edge paths, multi-turn rewriting, grounding, and citations."""

from __future__ import annotations

from pathlib import Path

import pytest

from ned_assistant.config import Settings
from ned_assistant.exceptions import GenerationError
from ned_assistant.generation.citations import extract_cited_pages, verify_citations_against_chunks
from ned_assistant.generation.grounding import (
    OFFICIAL_FALLBACK_REPLY,
    enforce_grounding_postcheck,
    load_system_prompt_with_context,
)
from ned_assistant.generation.qa_engine import NEDAdmissionAssistant
from ned_assistant.retrieval.bm25_index import BM25Index
from ned_assistant.retrieval.hybrid import HybridRetriever
from ned_assistant.retrieval.reranker import RetrievedChunk
from ned_assistant.retrieval.vector_store import LocalVectorStore
from ned_assistant.security.rate_limit import SlidingWindowRateLimiter

REPO_ROOT = Path(__file__).resolve().parents[2]


class _ScriptedLLM:
    def __init__(self, responses: list[str] | None = None, fail: bool = False) -> None:
        self.responses = list(responses or [])
        self.fail = fail

    def generate(self, contents, system_instruction=None, temperature=0.0):
        if self.fail:
            raise GenerationError("API down")
        if self.responses:
            return self.responses.pop(0), "scripted-gemini"
        return "Default answer", "scripted-gemini"


@pytest.mark.unit
def test_grounding_and_citation_edge_cases(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_system_prompt_with_context("ctx", system_prompt_path=tmp_path / "missing.txt")

    assert extract_cited_pages("See Page 71 for details.") == [71]
    assert verify_citations_against_chunks("No page cited here.", []) == []

    empty_ans, empty_warn = enforce_grounding_postcheck("   ", [], "fee?")
    assert empty_ans == OFFICIAL_FALLBACK_REPLY
    assert "empty_model_response" in empty_warn

    chunk = RetrievedChunk(
        chunk_id="c1",
        text="Admission fee Rs. 51,930/-.",
        pdf_page=100,
        printed_page=93,
        section="8.1",
    )
    _, unverified_warn = enforce_grounding_postcheck("See p. 12 for fee.", [chunk], "fee?")
    assert any("unverified_page_citations" in w for w in unverified_warn)


@pytest.mark.unit
def test_qa_engine_rate_limit_invalid_empty_retrieval_and_multiturn(tmp_path: Path):
    bm25 = BM25Index(index_path=tmp_path / "bm25.json")
    vs = LocalVectorStore(db_path=tmp_path / "vs.db")
    settings = Settings(_env_file=None, system_prompt_path=REPO_ROOT / "systemprompt.txt")
    empty_retriever = HybridRetriever(settings=settings, vector_store=vs, bm25_index=bm25)

    assistant = NEDAdmissionAssistant(
        settings=settings,
        retriever=empty_retriever,
        llm_client=_ScriptedLLM(["Standalone query about Self Finance fee", "Answer text"]),
        rate_limiter=SlidingWindowRateLimiter(max_requests=2, window_seconds=60),
    )

    # Empty retrieval returns official fallback
    r_empty = assistant.answer("What is the fee?", session_id="s1")
    assert r_empty.used_fallback is True
    assert "empty_retrieval" in r_empty.warnings

    # Empty query rejected cleanly
    r_inv = assistant.answer("   ", session_id="s1")
    assert r_inv.blocked is True
    assert "invalid_input" in r_inv.warnings

    # 3rd request hits rate limiter
    r_rl = assistant.answer("Another question?", session_id="s1")
    assert r_rl.blocked is True
    assert "rate_limited" in r_rl.warnings

    # Multi-turn rewrite works and falls back gracefully on LLM error
    history = [{"role": "user", "content": "What is the Regular fee?"}]
    rewritten = assistant.rewrite_followup_query(history, "What about self finance?")
    assert "Self Finance" in rewritten

    failing_assistant = NEDAdmissionAssistant(
        settings=settings,
        retriever=empty_retriever,
        llm_client=_ScriptedLLM(fail=True),
    )
    fallback_rewritten = failing_assistant.rewrite_followup_query(history, "What about self finance?")
    assert "Regular fee" in fallback_rewritten
    assert "self finance" in fallback_rewritten.lower()
    offline_empty = failing_assistant._build_offline_excerpt_fallback([], "timeout")
    assert "temporarily unavailable" in offline_empty.lower()
