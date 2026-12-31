"""Lightweight, deterministic language detector for English, Roman Urdu, and mixed queries."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel

LanguageCode = Literal["english", "roman_urdu", "mixed"]

# High-signal Roman Urdu function words and admission query markers
_ROMAN_URDU_TOKENS: frozenset[str] = frozenset(
    {
        "kya",
        "kia",
        "hai",
        "hain",
        "he",
        "ho",
        "hota",
        "hoti",
        "hote",
        "kaise",
        "kesay",
        "kese",
        "kitni",
        "kitna",
        "kitne",
        "konsi",
        "konsa",
        "konse",
        "kaun",
        "kab",
        "kahan",
        "kaha",
        "chahiye",
        "chahie",
        "chahye",
        "batao",
        "batayen",
        "bataiye",
        "bata",
        "dakhla",
        "dakhlay",
        "dakhle",
        "mein",
        "mai",
        "main",
        "me",
        "ka",
        "ki",
        "ke",
        "ko",
        "se",
        "par",
        "pe",
        "aur",
        "ya",
        "nahi",
        "nahin",
        "nai",
        "agar",
        "lekin",
        "magar",
        "wala",
        "wali",
        "wale",
        "liye",
        "liay",
        "banta",
        "banti",
        "lagti",
        "lagta",
        "milega",
        "milegi",
        "milta",
        "milti",
        "karna",
        "karni",
        "karne",
        "tareeqa",
        "tareeka",
        "tareekh",
        "aakhri",
        "akhri",
        "zaroori",
        "zarori",
        "kagazat",
        "kaghazat",
        "wapis",
        "wapas",
        "farak",
        "farq",
        "saal",
        "pehla",
        "pehlay",
        "pehle",
        "mera",
        "meri",
        "mere",
        "mujhe",
        "mujhy",
        "aap",
        "ap",
        "hum",
        "bohat",
        "bahut",
        "zyada",
        "kam",
        "kamazkam",
        "shart",
        "sharaait",
        "number",
        "darmiyan",
    }
)

_ENGLISH_FUNCTION_WORDS: frozenset[str] = frozenset(
    {
        "what",
        "is",
        "are",
        "how",
        "many",
        "much",
        "when",
        "where",
        "which",
        "who",
        "why",
        "can",
        "could",
        "would",
        "should",
        "does",
        "do",
        "the",
        "for",
        "from",
        "with",
        "between",
        "about",
        "under",
        "need",
        "required",
        "minimum",
        "difference",
        "explain",
        "tell",
        "please",
    }
)

_TOKEN_RE = re.compile(r"[a-zA-Z]+")
_URDU_SCRIPT_RE = re.compile(r"[\u0600-\u06FF]")


class LanguageDetection(BaseModel):
    """Result of classifying user query language."""

    language: LanguageCode
    roman_urdu_hits: int = 0
    english_hits: int = 0
    has_urdu_script: bool = False


def detect_language(text: str) -> LanguageDetection:
    """Classify a query as 'english', 'roman_urdu', or 'mixed'."""
    has_urdu_script = bool(_URDU_SCRIPT_RE.search(text))
    tokens = [t.lower() for t in _TOKEN_RE.findall(text)]
    if not tokens:
        return LanguageDetection(
            language="roman_urdu" if has_urdu_script else "english",
            has_urdu_script=has_urdu_script,
        )

    # Exclude 'main' when paired with 'campus' (English: "Main Campus")
    lowered = text.lower()
    ru_tokens = set(_ROMAN_URDU_TOKENS)
    if "main campus" in lowered:
        ru_tokens.discard("main")
    # Exclude 'se' when uppercase 'SE' (Software Engineering) or 'be'
    if re.search(r"\bSE\b", text):
        ru_tokens.discard("se")
    if re.search(r"\bME\b", text):
        ru_tokens.discard("me")

    ru_hits = sum(1 for t in tokens if t in ru_tokens)
    en_hits = sum(1 for t in tokens if t in _ENGLISH_FUNCTION_WORDS)

    if has_urdu_script:
        lang: LanguageCode = "mixed" if en_hits > 0 else "roman_urdu"
    elif ru_hits >= 2 and en_hits >= 2:
        lang = "mixed"
    elif ru_hits >= 2:
        lang = "roman_urdu"
    elif ru_hits == 1 and en_hits >= 1:
        lang = "mixed"
    elif ru_hits == 1 and len(tokens) <= 4:
        lang = "roman_urdu"
    else:
        lang = "english"

    return LanguageDetection(
        language=lang,
        roman_urdu_hits=ru_hits,
        english_hits=en_hits,
        has_urdu_script=has_urdu_script,
    )
