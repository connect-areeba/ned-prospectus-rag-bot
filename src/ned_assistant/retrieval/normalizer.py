"""Query normalization, bilingual expansion, and intent/ambiguity classification."""

from __future__ import annotations

import re

from pydantic import BaseModel

from ned_assistant.bilingual.glossary import expand_bilingual_query
from ned_assistant.bilingual.language import LanguageCode, detect_language

_WHITESPACE_RE = re.compile(r"\s+")
_EXACT_CODE_RE = re.compile(
    r"\b(?:R-\d+(?:\([a-z0-9]+\))?|SF-\d+|\d+\.\d+(?:\.\d+)?)(?![A-Za-z0-9])",
    re.IGNORECASE,
)

_OUT_OF_DOMAIN_KEYWORDS: frozenset[str] = frozenset(
    {
        "bitcoin",
        "cryptocurrency",
        "crypto",
        "ethereum",
        "weather",
        "cricket",
        "football",
        "recipe",
        "python script",
        "binary search",
        "javascript",
        "stock market",
        "movie",
        "song",
        "politics",
        "dubai campus",
    }
)

_AMBIGUOUS_FEE_MARKERS = ("fee", "fees", "tuition", "charges", "paisay", "paise")
_SCHEME_QUALIFIERS = ("regular", "self finance", "self-finance", "sf-", "r-", "tiest", "main campus", "foreign", "hostel", "refund")


class NormalizedQuery(BaseModel):
    """Structured normalized representation of an incoming user query."""

    original: str
    cleaned: str
    expanded: str
    language: LanguageCode
    exact_codes: list[str]
    is_likely_ambiguous: bool = False
    ambiguity_reason: str | None = None
    is_likely_out_of_domain: bool = False


def normalize_query(query: str) -> NormalizedQuery:
    """Clean, detect language, extract exact codes, and expand bilingual terms."""
    cleaned = _WHITESPACE_RE.sub(" ", query.strip())
    lang_info = detect_language(cleaned)
    expanded = expand_bilingual_query(cleaned)
    exact_codes = [m.group(0).upper() for m in _EXACT_CODE_RE.finditer(cleaned)]

    lowered = cleaned.lower()
    is_out_of_domain = any(kw in lowered for kw in _OUT_OF_DOMAIN_KEYWORDS)

    # Detect classic NED fee ambiguity (Regular vs Self-Finance not specified)
    is_ambiguous = False
    ambiguity_reason = None
    if (
        any(m in lowered for m in _AMBIGUOUS_FEE_MARKERS)
        and not any(q in lowered for q in _SCHEME_QUALIFIERS)
        and len(cleaned.split()) <= 10
        and "structure" not in lowered
        and "first year" not in lowered
    ):
        is_ambiguous = True
        ambiguity_reason = "Regular Scheme vs Self Finance Scheme not specified"

    return NormalizedQuery(
        original=query,
        cleaned=cleaned,
        expanded=expanded,
        language=lang_info.language,
        exact_codes=exact_codes,
        is_likely_ambiguous=is_ambiguous,
        ambiguity_reason=ambiguity_reason,
        is_likely_out_of_domain=is_out_of_domain,
    )
