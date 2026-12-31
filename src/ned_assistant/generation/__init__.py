"""Grounded answer generation, citation verification, and resilient Gemini client."""

from ned_assistant.generation.citations import (
    SourceCitation,
    build_citations_from_chunks,
    extract_cited_pages,
    verify_citations_against_chunks,
)
from ned_assistant.generation.grounding import (
    OFFICIAL_FALLBACK_REPLY,
    enforce_grounding_postcheck,
    load_system_prompt_with_context,
)
from ned_assistant.generation.llm_client import GeminiClient
from ned_assistant.generation.qa_engine import NEDAdmissionAssistant, QAResponse

__all__ = [
    "OFFICIAL_FALLBACK_REPLY",
    "GeminiClient",
    "NEDAdmissionAssistant",
    "QAResponse",
    "SourceCitation",
    "build_citations_from_chunks",
    "enforce_grounding_postcheck",
    "extract_cited_pages",
    "load_system_prompt_with_context",
    "verify_citations_against_chunks",
]
