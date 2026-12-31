"""Roman Urdu spelling variant and common admission typo normalization."""

from __future__ import annotations

import re

# Map common Roman Urdu spelling variants and admission typos -> canonical token
SPELLING_VARIANTS: dict[str, str] = {
    "feesein": "fees",
    "feesen": "fees",
    "feesain": "fees",
    "daakhla": "dakhla",
    "daakhlay": "dakhla",
    "dakhlay": "dakhla",
    "dakhle": "dakhla",
    "kitnee": "kitni",
    "kitnay": "kitne",
    "kyaa": "kya",
    "kia": "kya",
    "chahye": "chahiye",
    "chahie": "chahiye",
    "chaiye": "chahiye",
    "chahiyay": "chahiye",
    "batayein": "batao",
    "bataen": "batao",
    "bataiye": "batao",
    "batayen": "batao",
    "kaghazat": "kagazat",
    "kaagzat": "kagazat",
    "kagzaat": "kagazat",
    "tareeka": "tareeqa",
    "tarika": "tareeqa",
    "tareek": "tareekh",
    "tarikh": "tareekh",
    "akhri": "aakhri",
    "wapas": "wapis",
    "farq": "farak",
    "zarori": "zaroori",
    "merrit": "merit",
    "agregate": "aggregate",
    "eligiblity": "eligibility",
    "eligiability": "eligibility",
    "scholership": "scholarship",
    "scholarships": "scholarship",
    "hostal": "hostel",
    "domicyle": "domicile",
    "equivelance": "equivalence",
    "equivalency": "equivalence",
    "addmission": "admission",
    "admisssion": "admission",
    "programe": "programme",
    "programes": "programmes",
    "selffinance": "self finance",
}

_WORD_BOUNDARY_RE = re.compile(r"\b([A-Za-z]+)\b")


def normalize_bilingual_spelling(query: str) -> str:
    """Normalize Roman Urdu spelling variants and common admission typos while preserving casing of codes."""

    def _replace(match: re.Match[str]) -> str:
        word = match.group(1)
        replacement = SPELLING_VARIANTS.get(word.lower())
        return replacement if replacement is not None else word

    return _WORD_BOUNDARY_RE.sub(_replace, query)
