"""Deterministic offline multi-turn follow-up resolver for conversational queries."""

from __future__ import annotations

import re
from typing import Any

_FOLLOWUP_STARTERS: tuple[str, ...] = (
    "what about",
    "how about",
    "and what about",
    "and for",
    "what is it for",
    "what are they",
    "aur ",
    "uske ",
    "uskay ",
    "iski ",
    "iska ",
    "iske ",
    "unke ",
    "un ki ",
    "same for",
    "self finance",
    "regular scheme",
    "tiest",
)

_PRONOUN_MARKERS: frozenset[str] = frozenset(
    {"it", "its", "they", "them", "their", "this", "that", "those", "iska", "iski", "iske", "uske", "uskay"}
)

_WORD_RE = re.compile(r"[a-zA-Z0-9\-()]+")


def is_likely_followup(current_query: str) -> bool:
    """Return True if the query appears to depend on prior conversational context."""
    cleaned = current_query.strip().lower()
    words = _WORD_RE.findall(cleaned)
    if not words:
        return False
    if any(cleaned.startswith(prefix) for prefix in _FOLLOWUP_STARTERS):
        return True
    return len(words) <= 6 and any(w in _PRONOUN_MARKERS for w in words)


def resolve_followup_locally(
    chat_history: list[dict[str, Any]],
    current_query: str,
) -> str:
    """
    Carry over topic context from the most recent user message when `current_query`
    is a short follow-up or pronoun reference. Works deterministically offline.
    """
    if not chat_history or not is_likely_followup(current_query):
        return current_query.strip()

    last_user_msg = ""
    for turn in reversed(chat_history):
        if turn.get("role") == "user":
            candidate = str(turn.get("content", "")).strip()
            if candidate:
                last_user_msg = candidate
                break

    if not last_user_msg:
        return current_query.strip()

    # Keep the prior topic concise to avoid bloating the search query
    prior_snippet = last_user_msg[:140].rstrip("?!. ")
    return f"{prior_snippet} — {current_query.strip()}"
