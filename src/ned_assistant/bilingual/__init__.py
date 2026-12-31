"""Bilingual English and Roman Urdu language detection and query normalization."""

from ned_assistant.bilingual.glossary import (
    PROGRAM_SYNONYMS,
    ROMAN_URDU_GLOSSARY,
    expand_bilingual_query,
)
from ned_assistant.bilingual.language import LanguageDetection, detect_language

__all__ = [
    "PROGRAM_SYNONYMS",
    "ROMAN_URDU_GLOSSARY",
    "LanguageDetection",
    "detect_language",
    "expand_bilingual_query",
]
