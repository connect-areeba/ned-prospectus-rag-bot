# Troubleshooting Guide

| Issue | Likely Cause | Resolution |
|---|---|---|
| `Missing cached page: .cache/pages/page_1.json` when running `ingest.py` | `.cache/` is excluded by `.gitignore` and has not been generated locally yet. | Run `python ocr_pipeline.py` first to generate `.cache/pages/page_1..122.json` from `data/UGProspectus2025.pdf`. |
| Bot returns empty context or fallback on valid prospectus questions | `chroma_db/vector_store.db` does not exist yet or is empty. | Run `python ingest.py` to populate `chroma_db/vector_store.db`, then verify with `python test_retrieval.py`. |
| `404 NOT_FOUND` on Gemini model name | Configured `CHAT_MODEL` or `OCR_MODEL` is not enabled for your API key. | Run `python test_connection.py` to see active models and update `CHAT_MODEL` / `OCR_MODEL` in `.env`. |
| `429 RESOURCE_EXHAUSTED` during OCR or embedding | Google AI Studio free-tier per-minute token or request limit reached. | Wait ~60 seconds and re-run; both `ocr_pipeline.py` (`.cache/pages/`) and `ingest.py` (`.cache/embeddings_cache.json`) resume from disk cache. |
| `ModuleNotFoundError: No module named 'pypdfium2'` | `pypdfium2` is used by `ocr_pipeline.py` but not listed in `requirements.txt`. | Install with `pip install pypdfium2 Pillow`. |
| `GEMINI_API_KEY is not set` | `.env` file is missing or still contains the placeholder key. | Copy `.env.example` to `.env` and insert a valid Google AI Studio key. |
