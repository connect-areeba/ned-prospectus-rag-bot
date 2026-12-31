# Changelog

All notable changes to the **NED AI Admission Assistant** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [2.0.0] - Unreleased (`feat/ned-admission-assistant-upgrade`)

### Added
- **Modular Package (`src/ned_assistant/`)**: Pydantic-validated `Settings`, domain exception hierarchy, and secret/PII-redacting structured logging.
- **Upgraded Ingestion Pipeline**: Unified OCR/Vision-cache page loader, running-header cleanup, garbled rotated-page detection, table-to-row converter, SHA-256 deduplication, source-prospectus invariant validator, and `index_manifest.json` version tracking.
- **Hybrid Retrieval & Reranking**: Cached SQLite + NumPy vector store (`mtime_ns` auto-invalidation), persistent BM25 lexical index, Reciprocal Rank Fusion (RRF), exact-code/section reranker, and automatic offline BM25 fallback.
- **Bilingual Support**: Deterministic English / Roman Urdu / mixed language detector, Roman Urdu & NED abbreviation glossary, and spelling-variant/typo normalizer.
- **Grounded Generation & Reliability**: Resilient `GeminiClient` with model fallback, retry, and `CircuitBreaker`; structured `SourceCitation` cards; page & numeric-claim grounding verifiers; deterministic offline multi-turn follow-up resolver.
- **Admission Guides & Responsive UI**: Six source-grounded 2025 admission guides, bilingual starter chips, copy-response controls, skip-to-content accessibility link, mobile CSS hardening, and sidebar health indicator.
- **Security & Ops**: Prompt-injection & PII guardrails, sliding-window rate limiter, `python -m ned_assistant.health` probe, `.streamlit/config.toml`, non-root `Dockerfile`, and GitHub Actions CI.
- **Reproducible RAG Evaluation**: 22-case dev dataset (`eval/dataset.json`) and independent 24-case held-out dataset (`eval/held_out_dataset.json`) with 4-way benchmark reports.

### Fixed
- Fixed C-level `pypdfium2` thread-safety crash in `ocr_pipeline.py` by rendering PDF pages on the main thread prior to parallel Vision OCR.
- Updated default Gemini model IDs to live available Gemini 3.5/3.8 Flash models and added free-tier 429 retry-delay parsing during batched embeddings.
- Fixed narrow-viewport horizontal overflow in mobile Streamlit CSS.

### Removed
- Removed unused prototype files (`test.html`, `fill_db.py`) and untracked legacy `chroma_db/` binary artifacts.

## [1.0.0] - 2026-10-15 (`main`)

### Added
- Initial competition release of the NED Undergraduate Prospectus 2025 RAG Bot (`app.py`, `ask.py`, `retrieve.py`, `ingest.py`, `vector_store.py`, `ocr_pipeline.py`, `systemprompt.txt`).
