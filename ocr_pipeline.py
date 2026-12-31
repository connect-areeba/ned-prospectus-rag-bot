"""
ocr_pipeline.py - Parallel Gemini Vision OCR pipeline for scanned and rotated prospectus pages.
Supports full 122-page OCR or targeted re-OCR of specific/garbled landscape pages.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pypdfium2
from google import genai

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.config import get_settings  # noqa: E402
from ned_assistant.ingestion.loader import get_printed_page, load_pages_from_ocr_txt  # noqa: E402
from ned_assistant.logging_utils import get_logger  # noqa: E402

logger = get_logger("ocr_pipeline")


def _render_page_jpeg(doc: pypdfium2.PdfDocument, page_idx: int) -> bytes:
    """Render a single PDF page to JPEG bytes (must run on the thread that owns `doc`)."""
    page = doc[page_idx]
    pil_img = page.render(scale=1.4).to_pil()
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def ocr_single_page(
    page_idx: int,
    client: genai.Client,
    img_bytes: bytes | None = None,
    doc: pypdfium2.PdfDocument | None = None,
    force: bool = False,
) -> dict:
    """Transcribe one PDF page verbatim at temperature 0 and persist to .cache/pages/."""
    settings = get_settings()
    ocr_cache_dir = settings.pages_cache_dir
    ocr_cache_dir.mkdir(parents=True, exist_ok=True)

    pdf_page_num = page_idx + 1
    printed_page_num = get_printed_page(pdf_page_num, page_offset=settings.page_offset)
    cache_path = ocr_cache_dir / f"page_{pdf_page_num}.json"

    if not force and cache_path.exists():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if data.get("text", "").strip():
                return data
        except Exception:
            pass

    if img_bytes is None:
        if doc is None:
            raise ValueError("Either img_bytes or doc must be provided.")
        img_bytes = _render_page_jpeg(doc, page_idx)

    prompt = (
        "You are an expert OCR transcription engine. Transcribe this page from the "
        "NED University Undergraduate Prospectus 2025 verbatim (even if the table is rotated landscape).\n"
        "Strict rules:\n"
        "1. Do not summarize, infer, or invent any numbers.\n"
        "2. Output every table as a clean markdown table with exact headers, category codes, and counts.\n"
        "3. Preserve all headings as markdown headings (#, ##, ###).\n"
        "4. Mark genuinely illegible words as [illegible].\n"
        "5. Output only the transcribed content."
    )

    retries = 4
    base_sleep = 3.0
    while retries > 0:
        try:
            res = client.models.generate_content(
                model=settings.ocr_model,
                contents=[
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_bytes}},
                    prompt,
                ],
                config={"temperature": 0.0},
            )
            data = {
                "pdf_page": pdf_page_num,
                "printed_page": printed_page_num,
                "text": res.text or "",
            }
            cache_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            return data
        except Exception as exc:
            retries -= 1
            wait_time = base_sleep * (2 ** (3 - retries))
            logger.warning("[Page %d] OCR error (%s). Retrying in %.1fs", pdf_page_num, exc, wait_time)
            time.sleep(wait_time)
            if retries == 0:
                logger.error("[Page %d] OCR failed after retries.", pdf_page_num)
                return {"pdf_page": pdf_page_num, "printed_page": printed_page_num, "text": ""}
    return {"pdf_page": pdf_page_num, "printed_page": printed_page_num, "text": ""}


def run_ocr_for_pages(page_numbers: list[int], num_workers: int = 2, force: bool = False) -> None:
    """Run Gemini Vision OCR on the requested 1-indexed PDF page numbers."""
    settings = get_settings()
    api_key = settings.get_api_key_or_none()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is required for Vision OCR.")

    client = genai.Client(api_key=api_key)
    doc = pypdfium2.PdfDocument(str(settings.pdf_path))
    valid_pages = [p for p in page_numbers if 1 <= p <= len(doc)]
    logger.info("Running Vision OCR on %d pages: %s", len(valid_pages), valid_pages)

    # Render PDF pages sequentially on the main thread because pypdfium2 is not thread-safe.
    rendered_pages: dict[int, bytes] = {
        p: _render_page_jpeg(doc, p - 1) for p in valid_pages
    }
    doc.close()

    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = {
            executor.submit(ocr_single_page, p - 1, client, rendered_pages[p], None, force): p
            for p in valid_pages
        }
        for future in as_completed(futures):
            p = futures[future]
            res = future.result()
            logger.info("Completed Vision OCR for PDF page %d (%d chars)", p, len(res.get("text", "")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Vision OCR on NED Prospectus pages.")
    parser.add_argument(
        "--garbled-only",
        action="store_true",
        help="Re-OCR only pages flagged as garbled in data/UGProspectus2025_ocr.txt.",
    )
    parser.add_argument(
        "--pages",
        type=str,
        default="",
        help="Comma-separated 1-indexed PDF page numbers to OCR (e.g. 80,81,86).",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite existing cached pages.")
    args = parser.parse_args()

    cfg = get_settings()
    if args.pages:
        targets = [int(p.strip()) for p in args.pages.split(",") if p.strip().isdigit()]
    elif args.garbled_only:
        pages = load_pages_from_ocr_txt(cfg.ocr_txt_path, page_offset=cfg.page_offset)
        targets = [p.pdf_page for p in pages if p.is_garbled]
    else:
        doc_info = pypdfium2.PdfDocument(str(cfg.pdf_path))
        targets = list(range(1, len(doc_info) + 1))

    run_ocr_for_pages(targets, force=args.force)
