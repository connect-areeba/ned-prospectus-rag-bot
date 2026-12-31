"""Grounding safeguards, prompt rendering, and prospectus-year verification notices."""

from __future__ import annotations

import re
from pathlib import Path

from ned_assistant.generation.citations import (
    verify_citations_against_chunks,
    verify_numeric_claims_against_chunks,
)
from ned_assistant.retrieval.reranker import RetrievedChunk

OFFICIAL_FALLBACK_REPLY = (
    "I couldn't find that in the NED Undergraduate Prospectus 2025, so I don't want to guess. "
    "I can help with undergraduate admissions and eligibility, merit and seat categories, "
    "programmes and departments, and fees, scholarships and hostels. "
    "For anything else, please check with the NED admissions office."
)

ADMISSIONS_OFFICE_CONFIRM_LINE = (
    "Please confirm with the NED admissions office, as details can change."
)

_QUANTITATIVE_POLICY_RE = re.compile(
    r"(?i)\b(?:rs\.?|rupees|fee|fees|tuition|seat|seats|merit|aggregate|percentage|%|deadline|date|eligibility|criteria|hostel|scholarship|refund)\b"
)


def load_system_prompt_with_context(
    context_text: str,
    system_prompt_path: Path | str = Path("systemprompt.txt"),
) -> str:
    """
    Load `systemprompt.txt` verbatim and inject retrieved context strictly via
    `str.replace("{context}", ...)`.
    """
    path = Path(system_prompt_path)
    if not path.exists():
        raise FileNotFoundError(f"System prompt file not found: {path}")
    template = path.read_text(encoding="utf-8")
    return template.replace("{context}", context_text)


def enforce_grounding_postcheck(
    answer: str,
    chunks: list[RetrievedChunk],
    query: str,
    prospectus_year: str = "2025",
) -> tuple[str, list[str]]:
    """
    Post-check generated answer for:
    1. Fabricated page citations not present in retrieved chunks.
    2. Missing admissions-office verification line when fees/seats/dates/eligibility are stated.
    Returns `(final_answer, warnings)`.
    """
    warnings: list[str] = []
    final_answer = answer.strip()

    if not final_answer:
        return OFFICIAL_FALLBACK_REPLY, ["empty_model_response"]

    # 1. Check for ungrounded page citations and unverified numeric figures
    unverified_pages = verify_citations_against_chunks(final_answer, chunks)
    if unverified_pages:
        warnings.append(f"unverified_page_citations:{unverified_pages}")

    unverified_numbers = verify_numeric_claims_against_chunks(final_answer, chunks)
    if unverified_numbers:
        warnings.append(f"unverified_numeric_claims:{unverified_numbers}")

    # 2. Ensure admissions-office disclaimer is present on quantitative/policy answers
    is_fallback = "couldn't find that in the ned undergraduate prospectus" in final_answer.lower()
    is_refusal = "can't share that" in final_answer.lower() or "out of scope" in final_answer.lower()
    is_clarifying = final_answer.endswith("?") and len(final_answer) < 260

    if (
        not is_fallback
        and not is_refusal
        and not is_clarifying
        and (_QUANTITATIVE_POLICY_RE.search(query) or _QUANTITATIVE_POLICY_RE.search(final_answer))
        and "admissions office" not in final_answer.lower()
    ):
        final_answer = (
            f"{final_answer}\n\n"
            f"*Based on the NED Undergraduate Prospectus {prospectus_year}. "
            f"{ADMISSIONS_OFFICE_CONFIRM_LINE}*"
        )

    return final_answer, warnings
