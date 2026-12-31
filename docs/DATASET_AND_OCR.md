# Dataset & OCR Processing Documentation

## Source Dataset

- **Primary PDF**: `data/UGProspectus2025.pdf` — official 122-page **NED University of Engineering & Technology Undergraduate Prospectus 2025** (~37.9 MB).
- **Consolidated OCR Text**: `data/UGProspectus2025_ocr.txt` — 122 page-delimited text blocks (`===== PAGE 1 =====` through `===== PAGE 122 =====`, ~365 KB).

## Printed Page Offset Calibration

Front matter (cover, foreword, table of contents, vision/mission, quality assurance) occupies **PDF pages 1–7**. Printed page 1 begins at **PDF page 8**.

- `ocr_pipeline.py` (`get_printed_page`) applies:
  - `pdf_page <= 7` → `printed_page = pdf_page`
  - `pdf_page >= 8` → `printed_page = pdf_page - 7`
- Both `pdf_page` and `printed_page` are stored in chunk metadata so citations match the printed page numbers visible to students.

## Gemini Vision OCR Pipeline (`ocr_pipeline.py`)

Because `UGProspectus2025.pdf` is a scanned raster document, standard digital PDF text extraction yields 0 characters. `ocr_pipeline.py`:
1. Renders each page with `pypdfium2` at `scale=1.2` as JPEG (`quality=80`).
2. Sends the page image to Gemini Vision (`OCR_MODEL`) at `temperature=0.0` with strict verbatim transcription rules (markdown tables, markdown headings, `[illegible]` for blurry words).
3. Persists each page immediately to `.cache/pages/page_{N}.json` so runs are resumable and idempotent.
4. Runs `run_ocr_quality_checks()` to flag and re-OCR pages that are missing, shorter than 100 characters, or contain `[illegible]`.
