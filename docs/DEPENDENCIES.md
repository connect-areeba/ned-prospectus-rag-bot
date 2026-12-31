# Dependency Documentation

This document explains the packages declared in `requirements.txt` and additional runtime libraries imported by the original scripts.

## Declared in `requirements.txt`

| Package | Version Constraint | Role in Repository |
|---|---|---|
| `google-genai` | `>=1.0.0` | Official Google GenAI Python SDK used by `app.py`, `ask.py`, `retrieve.py`, `ingest.py`, `ocr_pipeline.py`, and `test_connection.py` for Gemini chat, Vision OCR, and embeddings. |
| `streamlit` | `>=1.35.0` | Interactive web chat UI in `app.py`. |
| `python-dotenv` | `>=1.0.0` | Loads `GEMINI_API_KEY`, `CHAT_MODEL`, `EMBED_MODEL`, and `OCR_MODEL` from `.env`. |
| `pydantic` | `>=2.0.0` | Data validation library (transitive dependency of `google-genai`). |
| `pdfplumber` | `>=0.11.0` | Retained from initial PDF inspection experiments (not used at runtime by `app.py`). |
| `chromadb` | `>=0.5.0` | Used only by the legacy `fill_db.py` prototype; runtime retrieval uses `vector_store.py` (SQLite + NumPy). |
| `sentence-transformers` | `>=3.0.0` | Retained from initial local-embedding experiments; runtime embeddings use `gemini-embedding-001`. |

## Additional Libraries Used by Scripts

- `numpy`: Imported directly by `vector_store.py` for normalized cosine similarity search (installed transitively by `streamlit`/`chromadb`, or install via `pip install numpy`).
- `pypdfium2` & `Pillow`: Imported by `ocr_pipeline.py` to render scanned PDF pages to JPEG images for Vision OCR.
- `pytest`: Recommended for running the non-intrusive regression and documentation tests in `tests/`.
