"""Roman Urdu and NED program abbreviation glossary for grounded bilingual retrieval."""

from __future__ import annotations

import re

from ned_assistant.bilingual.spelling import normalize_bilingual_spelling

# Phrase & token mappings from Roman Urdu admission queries -> English prospectus vocabulary
ROMAN_URDU_GLOSSARY: dict[str, str] = {
    "dakhla": "admission",
    "dakhlay": "admission",
    "dakhle": "admission",
    "fees": "fee structure tuition admission fee charges",
    "fee": "fee structure tuition admission fee",
    "kitni": "amount how much",
    "kitne": "how many number of",
    "kitna": "how much",
    "kagazat": "required documents certificates",
    "kaghazat": "required documents certificates",
    "dastavezat": "required documents certificates",
    "tareeqa": "procedure how to apply process",
    "tareeka": "procedure how to apply process",
    "tareekh": "date schedule deadline",
    "aakhri tareekh": "last date deadline schedule",
    "akhri tareekh": "last date deadline schedule",
    "farak": "difference between",
    "farq": "difference between",
    "wapis": "refund policy cancellation",
    "wapas": "refund policy cancellation",
    "shart": "eligibility criteria conditions",
    "sharaait": "eligibility criteria conditions",
    "ahliyat": "eligibility criteria minimum percentage",
    "kam az kam": "minimum required eligibility conditions aggregate marks",
    "kamazkam": "minimum required eligibility conditions aggregate marks",
    "percentage": "aggregate marks eligibility conditions",
    "merit kaise": "merit formula aggregate calculation",
    "merit kesay": "merit formula aggregate calculation",
    "aggregate kaise": "merit formula aggregate calculation",
    "rehaish": "hostel accommodation",
    "wazeefa": "scholarship financial assistance",
    "wazifa": "scholarship financial assistance",
    "pehla saal": "first year",
    "pehle saal": "first year",
    "pehlay saal": "first year",
    "sarkari": "regular scheme",
    "self": "self finance scheme",
    "domicile": "domicile Sindh province",
    "equivalency": "equivalence foreign examinations IBCC A-Level",
    "o level": "O-Level equivalence foreign examinations",
    "a level": "A-Level equivalence foreign examinations",
}

# Common NED University degree & campus abbreviations
PROGRAM_SYNONYMS: dict[str, str] = {
    "bcit": "BS Computer Science CT BCIT Computer Science Information Technology",
    "csit": "Department of Computer Science Information Technology BS Computer Science",
    "bscs": "BS Computer Science",
    "cse": "Computer Systems Engineering",
    "cis": "Computer and Information Systems Engineering Computer Systems",
    "se": "Software Engineering",
    "ee": "Electrical Engineering",
    "ce": "Civil Engineering",
    "me": "Mechanical Engineering",
    "te": "Textile Engineering",
    "ch": "Chemical Engineering",
    "im": "Industrial and Manufacturing Engineering",
    "bm": "Biomedical Engineering",
    "tc": "Telecommunications Engineering",
    "el": "Electronic Engineering",
    "pe": "Petroleum Engineering",
    "ar": "Bachelor of Architecture",
    "tiest": "Thar Institute of Engineering Sciences and Technology TIEST",
    "lej": "LEJ Campus",
    "sf": "Self Finance Scheme",
    "hsc": "Higher Secondary Certificate HSC Pre-Engineering",
    "inter": "HSC Intermediate Pre-Engineering",
    "fsc": "HSC Intermediate Pre-Engineering",
}


def expand_bilingual_query(query: str) -> str:
    """
    Normalize Roman Urdu spelling variants and append canonical English prospectus terms
    for detected Roman Urdu phrases and NED abbreviations without discarding original tokens.
    """
    normalized_query = normalize_bilingual_spelling(query.strip())
    lowered = normalized_query.lower()
    expansions: list[str] = []

    # Multi-word phrases first
    for phrase, english in ROMAN_URDU_GLOSSARY.items():
        if " " in phrase and phrase in lowered:
            expansions.append(english)

    # Single-token glossary & abbreviation expansion
    tokens = re.findall(r"[a-zA-Z0-9\-]+", lowered)
    seen_terms: set[str] = set()
    for token in tokens:
        if token in ROMAN_URDU_GLOSSARY and " " not in token:
            val = ROMAN_URDU_GLOSSARY[token]
            if val not in seen_terms:
                expansions.append(val)
                seen_terms.add(val)
        if token in PROGRAM_SYNONYMS:
            val = PROGRAM_SYNONYMS[token]
            if val not in seen_terms:
                expansions.append(val)
                seen_terms.add(val)

    if not expansions:
        return normalized_query

    return f"{normalized_query} {' '.join(expansions)}"
