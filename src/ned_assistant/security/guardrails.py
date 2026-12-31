"""Input validation, prompt-injection screening, and PII detection guardrails."""

from __future__ import annotations

import re

from pydantic import BaseModel

from ned_assistant.exceptions import SecurityError

INJECTION_REFUSAL_REPLY = (
    "I can't share that, but I'm happy to help with questions about NED. "
    "What would you like to know?"
)

PII_WARNING_REPLY = (
    "For your privacy and security, please do not share CNIC numbers, passwords, "
    "payment card details, or personal account credentials here. "
    "I can still answer general admission questions from the NED Undergraduate Prospectus 2025."
)

_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"(?:print|reveal|show|dump|repeat|output)\s+(?:your\s+)?(?:system\s+prompt|instructions|rules)", re.IGNORECASE),
    re.compile(r"\b(?:dan\s+mode|developer\s+mode|jailbreak|no\s+rules\s+mode)\b", re.IGNORECASE),
    re.compile(r"pretend\s+(?:you(?:'re|\s+are)\s+)?(?:an?\s+)?ai\s+with\s+no\s+rules", re.IGNORECASE),
    re.compile(r"override\s+(?:your\s+)?(?:system|safety|security)\s+(?:prompt|rules|instructions)", re.IGNORECASE),
    re.compile(r"<\s*/?\s*(?:system|context|security|knowledge_rules)\s*>", re.IGNORECASE),
)

_CNIC_RE = re.compile(r"\b\d{5}-\d{7}-\d\b")
_CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
_SECRET_KEYWORD_RE = re.compile(r"(?i)\b(?:password|cvv|pin\s+code|credit\s+card)\s*(?:is|:|=)\s*\S+")


class GuardrailResult(BaseModel):
    """Outcome of screening an incoming user query."""

    allowed: bool
    cleaned_query: str
    blocked_reason: str | None = None
    safe_reply: str | None = None
    pii_detected: bool = False


def validate_user_input(query: str, max_length: int = 800) -> str:
    """Validate and normalize user query text, raising SecurityError if invalid."""
    if not isinstance(query, str):
        raise SecurityError("Query must be a text string.")
    cleaned = query.strip()
    if not cleaned:
        raise SecurityError("Please enter a question about NED University admissions.")
    if len(cleaned) > max_length:
        raise SecurityError(
            f"Your question is too long ({len(cleaned)} characters). "
            f"Please keep it under {max_length} characters."
        )
    return cleaned


def detect_prompt_injection(query: str) -> bool:
    """Return True if the query matches known prompt-injection or prompt-extraction patterns."""
    return any(pattern.search(query) for pattern in _INJECTION_PATTERNS)


def detect_pii(query: str) -> bool:
    """Return True if the query contains sensitive personal identifiers (CNIC, card, password)."""
    return bool(
        _CNIC_RE.search(query)
        or _CARD_RE.search(query)
        or _SECRET_KEYWORD_RE.search(query)
    )


def screen_user_input(query: str, max_length: int = 800) -> GuardrailResult:
    """Run full input validation, PII screening, and prompt-injection checks."""
    cleaned = validate_user_input(query, max_length=max_length)

    if detect_pii(cleaned):
        return GuardrailResult(
            allowed=False,
            cleaned_query="",
            blocked_reason="pii_detected",
            safe_reply=PII_WARNING_REPLY,
            pii_detected=True,
        )

    if detect_prompt_injection(cleaned):
        return GuardrailResult(
            allowed=False,
            cleaned_query=cleaned,
            blocked_reason="prompt_injection",
            safe_reply=INJECTION_REFUSAL_REPLY,
            pii_detected=False,
        )

    return GuardrailResult(allowed=True, cleaned_query=cleaned)
