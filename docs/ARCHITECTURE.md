# System Architecture

This document describes the architecture of the **NED Undergraduate Prospectus 2025 RAG Bot** as implemented in the original codebase (`main`).

## High-Level Data Flow

```mermaid
flowchart TD
    PDF["data/UGProspectus2025.pdf (122 Scanned Pages)"] --> OCR["ocr_pipeline.py (pypdfium2 + Gemini Vision OCR)"]
    OCR --> CACHE[".cache/pages/page_1..122.json"]
    CACHE --> INGEST["ingest.py (Table Restructuring + Structure-Aware Chunker)"]
    INGEST --> EMBED["gemini-embedding-001 + .cache/embeddings_cache.json"]
    EMBED --> STORE["vector_store.py (SQLite + NumPy: chroma_db/vector_store.db)"]
    USER["User Query"] --> UI["app.py (Streamlit UI) / ask.py (CLI)"]
    UI --> RETRIEVE["retrieve.py (Top-k Cosine Similarity + Printed Page Offset)"]
    STORE --> RETRIEVE
    RETRIEVE --> PROMPT["systemprompt.txt (Exact str.replace('{context}', ...))"]
    PROMPT --> LLM["google-genai SDK (Gemini Flash with Model Fallback)"]
    LLM --> UI
```

## Architectural Layers

1. **OCR & Extraction (`ocr_pipeline.py`)**: Renders scanned PDF pages via `pypdfium2` and transcribes them verbatim at `temperature=0.0` using Gemini Vision into `.cache/pages/page_N.json`, preserving the printed page offset (`PDF Page - 7` for `pdf_page >= 8`).
2. **Ingestion & Indexing (`ingest.py`, `vector_store.py`)**: Converts markdown tables into self-contained repeated-header rows, chunks pages with heading/section awareness (~1800 chars, 350 overlap), caches SHA-256 keyed embeddings in `.cache/embeddings_cache.json`, and persists vectors in SQLite (`chroma_db/vector_store.db`).
3. **Retrieval (`retrieve.py`)**: Embeds the user query with `gemini-embedding-001`, performs cosine similarity search via `LocalVectorStore`, and formats results as `[Page N, Section X]`.
4. **Generation & Prompt Integrity (`ask.py`, `systemprompt.txt`)**: Injects retrieved context into `systemprompt.txt` using `str.replace("{context}", ...)` and invokes Gemini Flash with ordered fallback models.
5. **Presentation (`app.py`)**: Streamlit chat UI with warm beige (`#FEF9EB`) and dusk blue (`#304D6D`) styling, custom SVG avatars, sidebar starter questions, multi-turn query rewriting (`build_standalone_query`), and optional source chunk inspection.
