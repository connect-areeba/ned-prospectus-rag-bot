# CONTEXT.md — Project State, Audit & Phase Log

## Repository & Git Metadata

- **Repository**: `https://github.com/connect-areeba/ned-prospectus-rag-bot`
- **Default Branch**: `main`
- **Initial Commit Count**: `1` (`8213531 Initial commit - NED Admissions Assistant RAG Bot`)
- **Development Branch**: `feat/ned-admission-assistant-upgrade`
- **Python Environment**: Python 3.12.10 (`.venv` local virtual environment)

## Phase 0 Audit Findings

### Existing Working Components
- `app.py`: Streamlit chat UI with warm beige (`#FEF9EB`) and dusk blue (`#304D6D`) palette, custom SVG avatars, sidebar starter prompts, and multi-turn query rewriting.
- `ask.py`: CLI QA pipeline injecting retrieved context into `systemprompt.txt` via `str.replace("{context}", ...)`.
- `retrieve.py`: Top-k dense vector retrieval formatting chunks with `[Page N, Section X]`.
- `vector_store.py`: SQLite + NumPy cosine similarity vector store (`LocalVectorStore`).
- `ingest.py`: Markdown table-to-row converter and structure-aware chunker with SHA-256 embedding cache.
- `ocr_pipeline.py`: Parallel `pypdfium2` + Gemini Vision OCR pipeline with page offset (`PDF Page - 7` for `pdf_page >= 8`).
- `systemprompt.txt`: Well-structured competition system prompt with grounding, tone, refusal, and security rules.
- `data/UGProspectus2025.pdf` (37.9 MB, 122 pages) and `data/UGProspectus2025_ocr.txt` (365,523 chars across 122 `===== PAGE N =====` markers).

### Technical Debt, Bugs & Gaps Identified
1. **Broken Out-of-the-Box Knowledge Base**:
   - `chroma_db/vector_store.db` is missing from the repo (only a legacy `chroma_db/chroma.sqlite3` from `fill_db.py` exists).
   - `.cache/pages/` is missing from the repo, so `ingest.py` crashes with `FileNotFoundError` instead of ingesting `data/UGProspectus2025_ocr.txt` or PDF.
   - Landscape seat-distribution tables (e.g., PDF page 80+) in `data/UGProspectus2025_ocr.txt` have rotated/garbled Tesseract OCR text and require clean extraction/validation.
2. **Stale & Unused Files**:
   - `test.html` is a leftover PyPI homepage HTML dump.
   - `fill_db.py` is an unused LangChain tutorial script (`collection="growing_vegetables"`).
   - `chroma_db/chroma.sqlite3` and `chroma_db/4a2a68ba-...` are stale ChromaDB artifacts tracked despite `.gitignore`.
3. **Dependency & Model Configuration Issues**:
   - `requirements.txt` omits `numpy` and `pypdfium2` while listing unused heavy dependencies (`chromadb`, `sentence-transformers`, `pdfplumber`).
   - `.env.example`, `app.py`, `ask.py`, and `ocr_pipeline.py` default to non-existent model IDs (`gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`).
4. **Architecture & Reliability Gaps**:
   - Flat script structure with duplicated Gemini client setup and model fallback logic.
   - No centralized settings validation, structured logging, linting (`ruff`), automated tests (`pytest`), or CI.
   - Vector store reloads and JSON-parses all embeddings from SQLite on every query (no in-memory caching).
   - Pure dense retrieval only — no hybrid BM25 lexical search, no RRF fusion, no reranking, no Roman Urdu query normalization, and no low-confidence/off-topic handling.
   - No prompt-injection middleware, no input length/PII sanitizer, no rate limiting, no structured source citation cards, no copy-response control, and no reproducible RAG evaluation suite.

## Phase Progress Log

| Phase | Status | Summary | Verification |
|---|---|---|---|
| Phase 0 — Context recovery & audit | In Progress | Cloned repo, created dev branch, audited codebase/OCR/Git, wrote `AGENTS.md`, `CONTEXT.md`, `PLAN.md` | Pending commit |
| Phase 1 — Engineering foundations | Pending | Package layout, Pydantic config, logging, error handling, ruff, pytest, dead-file cleanup | — |
| Phase 2 — Document ingestion | Pending | Unified OCR/PDF loader, table parser, rotated-page recovery, deduplication, validation | — |
| Phase 3 — Retrieval engine | Pending | Cached vector store, BM25 + dense hybrid RRF, query normalization, reranking, confidence gating | — |
| Phase 4 — Answer generation | Pending | Grounded generator, structured citations, uncertainty & historical-policy disclaimers | — |
| Phase 5 — Bilingual support | Pending | English, Roman Urdu, and code-switched query normalization & response grounding | — |
| Phase 6 — Admission assistant features | Pending | Structured guides for programs, eligibility, documents, procedures, fees, FAQs, staleness notices | — |
| Phase 7 — User interface | Pending | Responsive accessible Streamlit UI, citation cards, copy button, history, clear, error/loading states | — |
| Phase 8 — Security & reliability | Pending | Prompt injection guard, PII filter, rate limiter, input validation, graceful degradation | — |
| Phase 9 — RAG evaluation | Pending | Reproducible dataset (EN + Roman Urdu + ambiguous + unanswerable) & baseline vs upgraded metrics | — |
| Phase 10 — Testing & optimization | Pending | Unit, integration, E2E, retrieval regression, UI verification, benchmarks, GitHub Actions CI | — |
| Phase 11 — Documentation & release | Pending | README, architecture diagrams, screenshots, evaluation results, limitations, disclaimer | — |
