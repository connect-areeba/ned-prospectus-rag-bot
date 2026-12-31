"""End-to-end grounded QA engine coordinating security, hybrid retrieval, and Gemini generation."""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, Field

from ned_assistant.bilingual.language import LanguageCode
from ned_assistant.config import Settings, get_settings
from ned_assistant.exceptions import (
    ConfigurationError,
    GenerationError,
    RateLimitError,
    SecurityError,
)
from ned_assistant.generation.citations import SourceCitation, build_citations_from_chunks
from ned_assistant.generation.conversation import resolve_followup_locally
from ned_assistant.generation.grounding import (
    OFFICIAL_FALLBACK_REPLY,
    enforce_grounding_postcheck,
    load_system_prompt_with_context,
)
from ned_assistant.generation.llm_client import GeminiClient
from ned_assistant.logging_utils import get_logger
from ned_assistant.retrieval.hybrid import HybridRetriever, RetrievalMode
from ned_assistant.security.guardrails import screen_user_input
from ned_assistant.security.rate_limit import SlidingWindowRateLimiter

logger = get_logger("generation.qa_engine")


class QAResponse(BaseModel):
    """Structured answer response returned to CLI, API, or Streamlit UI."""

    answer: str
    citations: list[SourceCitation] = Field(default_factory=list)
    language: LanguageCode = "english"
    retrieval_mode: RetrievalMode = "empty"
    rewritten_query: str = ""
    model_used: str = ""
    prospectus_year: str = "2025"
    used_fallback: bool = False
    blocked: bool = False
    warnings: list[str] = Field(default_factory=list)
    latency_ms: float = 0.0
    raw_context: str = ""


class NEDAdmissionAssistant:
    """High-reliability bilingual RAG assistant grounded in the NED Undergraduate Prospectus."""

    def __init__(
        self,
        settings: Settings | None = None,
        retriever: HybridRetriever | None = None,
        llm_client: GeminiClient | None = None,
        rate_limiter: SlidingWindowRateLimiter | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.retriever = retriever or HybridRetriever(settings=self.settings)
        self.llm_client = llm_client or GeminiClient(settings=self.settings)
        self.rate_limiter = rate_limiter or SlidingWindowRateLimiter(
            max_requests=self.settings.rate_limit_max_requests,
            window_seconds=self.settings.rate_limit_window_seconds,
        )

    def rewrite_followup_query(
        self,
        chat_history: list[dict[str, Any]],
        current_question: str,
    ) -> str:
        """Resolve pronouns/follow-ups using recent turns; fall back safely to original query."""
        if not chat_history:
            return current_question

        recent = chat_history[-4:]
        history_lines = [
            f"{turn.get('role', 'user').capitalize()}: {str(turn.get('content', ''))[:300]}"
            for turn in recent
        ]
        prompt = (
            f"Rewrite the latest user message into one standalone search query for the "
            f"NED Undergraduate Prospectus {self.settings.prospectus_year}. "
            "Preserve any program names, schemes (Regular/Self Finance), or Roman Urdu meaning. "
            "Output ONLY the search query string.\n\n"
            f"History:\n{'\n'.join(history_lines)}\n\n"
            f"Current: {current_question}\n\nQuery:"
        )
        try:
            rewritten, _ = self.llm_client.generate(contents=prompt, temperature=0.0)
            cleaned = rewritten.strip().strip('"').strip("'")
            return cleaned if cleaned else resolve_followup_locally(chat_history, current_question)
        except Exception:
            return resolve_followup_locally(chat_history, current_question)

    def _build_offline_excerpt_fallback(
        self,
        citations: list[SourceCitation],
        reason: str,
    ) -> str:
        """Graceful degradation when Gemini API is temporarily unavailable."""
        if not citations:
            return (
                "The AI generation service is temporarily unavailable, and no matching prospectus "
                "passages were found. Please try again shortly or consult the NED Admissions Office "
                "(www.neduet.edu.pk/admission)."
            )
        bullets = "\n".join(
            f"- **Page {c.printed_page} ({c.section})**: {c.excerpt}"
            for c in citations[:3]
        )
        return (
            f"The AI response service is temporarily unavailable ({reason}). "
            f"Here are the most relevant passages from the NED Undergraduate Prospectus "
            f"{self.settings.prospectus_year}:\n\n{bullets}\n\n"
            "Please confirm with the NED admissions office, as details can change."
        )

    def answer(
        self,
        question: str,
        chat_history: list[dict[str, Any]] | None = None,
        session_id: str = "default",
        top_k: int | None = None,
        enforce_rate_limit: bool = True,
    ) -> QAResponse:
        """Run full guarded RAG pipeline and return a structured QAResponse."""
        t0 = time.perf_counter()

        # 1. Rate limiting
        if enforce_rate_limit:
            try:
                self.rate_limiter.check(session_id)
            except RateLimitError as exc:
                return QAResponse(
                    answer=str(exc),
                    prospectus_year=self.settings.prospectus_year,
                    blocked=True,
                    warnings=["rate_limited"],
                    latency_ms=round((time.perf_counter() - t0) * 1000, 2),
                )

        # 2. Input validation, PII check, and prompt-injection screening
        try:
            guard = screen_user_input(question, max_length=self.settings.max_query_length)
        except SecurityError as exc:
            return QAResponse(
                answer=str(exc),
                prospectus_year=self.settings.prospectus_year,
                blocked=True,
                warnings=["invalid_input"],
                latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            )

        if not guard.allowed:
            return QAResponse(
                answer=guard.safe_reply or OFFICIAL_FALLBACK_REPLY,
                prospectus_year=self.settings.prospectus_year,
                blocked=True,
                warnings=[guard.blocked_reason or "blocked"],
                latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            )

        cleaned_question = guard.cleaned_query

        # 3. Optional multi-turn query rewrite
        search_query = (
            self.rewrite_followup_query(chat_history, cleaned_question)
            if chat_history
            else cleaned_question
        )

        # 4. Hybrid retrieval + reranking
        retrieval = self.retriever.retrieve(search_query, top_k=top_k or self.settings.top_k)
        context_text = retrieval.format_context()
        citations = build_citations_from_chunks(retrieval.chunks)

        if not retrieval.chunks:
            return QAResponse(
                answer=OFFICIAL_FALLBACK_REPLY,
                citations=[],
                language=retrieval.query.language,
                retrieval_mode=retrieval.mode,
                rewritten_query=search_query,
                prospectus_year=self.settings.prospectus_year,
                used_fallback=True,
                warnings=["empty_retrieval"],
                latency_ms=round((time.perf_counter() - t0) * 1000, 2),
                raw_context="",
            )

        # 5. Build grounded system prompt via exact str.replace("{context}", ...)
        system_instruction = load_system_prompt_with_context(
            context_text=context_text,
            system_prompt_path=self.settings.system_prompt_path,
        )

        # 6. Build multi-turn payload
        contents: list[dict[str, Any]] = []
        if chat_history:
            for turn in chat_history[-4:]:
                role = "user" if turn.get("role") == "user" else "model"
                contents.append({"role": role, "parts": [{"text": str(turn.get("content", ""))}]})
        contents.append({"role": "user", "parts": [{"text": cleaned_question}]})

        # 7. Generate grounded response with graceful degradation on service failure
        try:
            raw_answer, model_used = self.llm_client.generate(
                contents=contents,
                system_instruction=system_instruction,
                temperature=0.0,
            )
        except (ConfigurationError, GenerationError) as exc:
            logger.error("Generation unavailable: %s", exc)
            fallback_text = self._build_offline_excerpt_fallback(
                citations=citations,
                reason="API unavailable",
            )
            return QAResponse(
                answer=fallback_text,
                citations=citations,
                language=retrieval.query.language,
                retrieval_mode=retrieval.mode,
                rewritten_query=search_query,
                prospectus_year=self.settings.prospectus_year,
                used_fallback=True,
                warnings=["llm_service_unavailable"],
                latency_ms=round((time.perf_counter() - t0) * 1000, 2),
                raw_context=context_text,
            )

        # 8. Post-check citations and prospectus-year / admissions-office disclaimer
        final_answer, warnings = enforce_grounding_postcheck(
            answer=raw_answer,
            chunks=retrieval.chunks,
            query=cleaned_question,
            prospectus_year=self.settings.prospectus_year,
        )
        used_fallback = "couldn't find that in the ned undergraduate prospectus" in final_answer.lower()

        return QAResponse(
            answer=final_answer,
            citations=[] if used_fallback else citations,
            language=retrieval.query.language,
            retrieval_mode=retrieval.mode,
            rewritten_query=search_query,
            model_used=model_used,
            prospectus_year=self.settings.prospectus_year,
            used_fallback=used_fallback,
            warnings=warnings,
            latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            raw_context=context_text,
        )
