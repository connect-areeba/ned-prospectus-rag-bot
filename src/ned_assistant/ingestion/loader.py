"""Prospectus page loader supporting OCR text, cached Vision JSON pages, and PDF metadata."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ned_assistant.exceptions import IngestionError
from ned_assistant.ingestion.models import ProspectusPage

_PAGE_SPLIT_RE = re.compile(r"===== PAGE (\d+) =====")
_RUNNING_CHROME_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^\s*[€@©®>(\s]*www\.neduet\.edu(?:\.pk)?\s*$", re.IGNORECASE),
    re.compile(r"^\s*[)©@#~\s]*NEDUET\s+Official\s*$", re.IGNORECASE),
    re.compile(r"^\s*UNDERGRADUATE\s+[\*\-%\"'©!\s]*NED\s+UNIVERSITY.*$", re.IGNORECASE),
    re.compile(r"^\s*PROSPECTUS\s+2025\s+OF\s+ENGINEERING\s*&\s*TECHNOLOGY\s*$", re.IGNORECASE),
]
_GARBLED_BRACKET_RE = re.compile(r"(\[[^\]]{0,2}\]){4,}")
_REVERSED_OCR_TOKENS = ("peog", "Bujeeu", "ja;ndWoD", "pueog", "jeo1pa", "ulppnelz")


def get_printed_page(pdf_page: int, page_offset: int = 7) -> int:
    """Map 1-indexed PDF page number to printed prospectus page number."""
    if pdf_page <= page_offset:
        return pdf_page
    return pdf_page - page_offset


def clean_page_text(raw_text: str) -> str:
    """Remove repetitive running header/footer OCR noise while preserving content."""
    cleaned_lines: list[str] = []
    for line in raw_text.replace("\r\n", "\n").split("\n"):
        if any(pattern.match(line) for pattern in _RUNNING_CHROME_PATTERNS):
            continue
        cleaned_lines.append(line.rstrip())
    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_page_garbled(text: str) -> bool:
    """Detect rotated or severely corrupted OCR pages (e.g., sideways landscape tables)."""
    stripped = text.strip()
    if not stripped:
        return False
    if any(token in stripped for token in _REVERSED_OCR_TOKENS):
        return True
    if _GARBLED_BRACKET_RE.search(stripped):
        return True

    # High ratio of non-alphanumeric symbol noise relative to readable words
    non_space = [ch for ch in stripped if not ch.isspace()]
    if len(non_space) < 80:
        return False
    weird = sum(1 for ch in non_space if not (ch.isalnum() or ch in ".,;:-/()%|&+'\"#*\n"))
    return (weird / len(non_space)) > 0.22


def load_pages_from_ocr_txt(
    ocr_txt_path: Path,
    page_offset: int = 7,
) -> list[ProspectusPage]:
    """Parse consolidated `===== PAGE N =====` OCR text file into ProspectusPage models."""
    if not ocr_txt_path.exists():
        raise IngestionError(f"OCR text file not found: {ocr_txt_path}")

    raw = ocr_txt_path.read_text(encoding="utf-8", errors="replace")
    parts = _PAGE_SPLIT_RE.split(raw)
    if len(parts) < 3:
        raise IngestionError(f"No '===== PAGE N =====' markers found in {ocr_txt_path}")

    pages: list[ProspectusPage] = []
    for i in range(1, len(parts), 2):
        pdf_page = int(parts[i])
        text = clean_page_text(parts[i + 1])
        pages.append(
            ProspectusPage(
                pdf_page=pdf_page,
                printed_page=get_printed_page(pdf_page, page_offset=page_offset),
                text=text,
                source="ocr_txt",
                is_garbled=is_page_garbled(text),
            )
        )
    pages.sort(key=lambda p: p.pdf_page)
    return pages


def load_pages_from_cache(
    pages_dir: Path,
    page_offset: int = 7,
) -> dict[int, ProspectusPage]:
    """Load per-page Gemini Vision JSON cache files (`page_N.json`) if present."""
    cached: dict[int, ProspectusPage] = {}
    if not pages_dir.exists():
        return cached

    for json_file in sorted(pages_dir.glob("page_*.json")):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        match = re.search(r"page_(\d+)\.json$", json_file.name)
        fallback_num = int(match.group(1)) if match else 1
        pdf_page = int(data.get("pdf_page", data.get("page", fallback_num)))
        printed_page = int(
            data.get("printed_page", get_printed_page(pdf_page, page_offset=page_offset))
        )
        text = clean_page_text(str(data.get("text", "")))
        if not text:
            continue
        cached[pdf_page] = ProspectusPage(
            pdf_page=pdf_page,
            printed_page=printed_page,
            text=text,
            source="vision_cache",
            is_garbled=is_page_garbled(text),
        )
    return cached


def load_prospectus_pages(
    pages_dir: Path | None = None,
    ocr_txt_path: Path | None = None,
    page_offset: int = 7,
) -> list[ProspectusPage]:
    """
    Load prospectus pages by merging available sources.
    Vision OCR cache pages override OCR text pages on a per-page basis so
    re-OCR'd landscape tables automatically replace garbled Tesseract pages.
    """
    merged: dict[int, ProspectusPage] = {}

    if ocr_txt_path is not None and ocr_txt_path.exists():
        for page in load_pages_from_ocr_txt(ocr_txt_path, page_offset=page_offset):
            merged[page.pdf_page] = page

    if pages_dir is not None and pages_dir.exists():
        for pdf_page, page in load_pages_from_cache(pages_dir, page_offset=page_offset).items():
            merged[pdf_page] = page

    if not merged:
        raise IngestionError(
            "No prospectus pages could be loaded. Provide data/UGProspectus2025_ocr.txt or .cache/pages/."
        )

    return [merged[k] for k in sorted(merged)]
