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
| Phase 0 — Context recovery & audit | Done | Cloned repo, created `feat/ned-admission-assistant-upgrade`, audited codebase/OCR/Git, wrote `AGENTS.md`, `CONTEXT.md`, `PLAN.md`, added baseline smoke tests (`6ae6f4d`..`40b0b7c`) | 4/4 baseline tests pass |
| Phase 1 — Engineering foundations | Done | Removed dead files, hardened `.gitignore`, fixed `.env.example`, streamlined `requirements.txt` + `requirements-dev.txt`, added `pyproject.toml`, built `config.py`, `exceptions.py`, `logging_utils.py` (`73cc37d`..`72bc575`) | 16/16 tests pass, `ruff check` clean |
| Phase 2 — Document ingestion | Done | Unified OCR/cache loader, garbled-page detection, thread-safe Vision OCR recovery of pages 80/81/86, table-to-row converter, structure-aware chunker + dedupe (313 chunks, 4 duplicates removed, 0 garbled pages), validator (`ddcea68`..`d9ea110`, `154c78e`) | 11/11 ingestion tests pass; validation passed |
| Phase 3 — Retrieval engine | Done | Cached SQLite+NumPy `LocalVectorStore`, persistent `BM25Index`, `HybridRetriever` RRF + BM25 fallback, `normalizer.py`, `reranker.py`, calibrated weights (`88871bb`..`5c74eba`, `fe9b1e7`) | 100.0% Hybrid Hit@5, 0.899 MRR@5 |
| Phase 4 — Answer generation | Done | `GeminiClient` with fallback/retry, structured `SourceCitation` cards & verifier, grounding post-check, `NEDAdmissionAssistant` with offline excerpt fallback (`92c958c`..`1002c80`) | 6/6 live LLM spot-checks grounded |
| Phase 5 — Bilingual support | Done | Deterministic EN / Roman Urdu / mixed language detector + Roman Urdu & NED abbreviation glossary (`84dc4cb`, `34dce42`, `fe9b1e7`) | 100.0% Roman Urdu Hit@5 (both Hybrid & Offline BM25) |
| Phase 6 — Admission assistant features | Done | Source-grounded guides for all 6 admission topics + bilingual suggested prompts + staleness/unofficial disclaimers (`53d4efc`) | 3/3 domain guide tests pass |
| Phase 7 — User interface | Done | Responsive accessible Streamlit UI with citation cards, copy button, Admission Guides tab, mobile CSS overflow fix (`3420198`..`f41f6aa`) | Verified on Desktop (`1280x900`) & Mobile (`430x900`) |
| Phase 8 — Security & reliability | Done | Prompt-injection guard, PII detector, input validation, sliding-window rate limiter, secret-redacting logger (`f63d2e1`, `4170dc9`) | 8/8 security tests pass |
| Phase 9 — RAG evaluation | Done | 22-case bilingual/ambiguous/unanswerable dataset, metrics, 4-way benchmark runner & recorded reports (`73bc25a`..`48c8de2`, `2c47bc0`) | Real unfabricated metrics saved in `eval/results/` |
| Phase 10 — Testing & optimization | Done | 66 automated tests (unit, integration, retrieval regression, E2E) at 87% coverage, <35ms offline retrieval latency, GitHub Actions CI (`fc54b7e`..`e18ec1e`) | 66/66 passed, `ruff` 0 errors |
| Phase 11 — Documentation & release | Done | Updated `readme.md` with Mermaid architecture diagram, evaluation table, desktop/mobile screenshots, limitations, deployment guide, and unofficial disclaimer | Ready for review on dev branch |
| Phase 12A — Git privacy remediation | Done | Configured local noreply email `232432650+connect-areeba@users.noreply.github.com`, created `backup/pre-email-remediation`, updated email metadata on 48 unpublished commits (`main` unchanged, tree hash `cb016151...` identical, 0 secrets), pushed `feat/ned-admission-assistant-upgrade` | Synced with `origin` |
| Phase 12B — Advanced quality audit | Done | Audited coverage gaps (`llm_client.py` 26%, `pipeline.py` 39%, `runner.py` 75%, `qa_engine.py` 77%) and identified upgrades: index manifest/versioning, mtime cache invalidation, Roman Urdu typo normalizer, offline multi-turn resolver, numeric claim grounding check, circuit breaker, held-out eval set, health check, deployment config | Plan added to `PLAN.md` |
| Phase 12C — Incremental implementation | Done | Added 28 targeted unit/regression tests lifting coverage 87% -> 97% (94 tests), Roman Urdu spelling normalizer, offline multi-turn follow-up resolver, `index_manifest.json` version tracking, mtime cache invalidation, numeric claim grounding verifier, Gemini API circuit breaker, 24-case independent held-out eval dataset (`0.857` Hybrid MRR vs `0.740` dense-only), startup health CLI, skip-to-content accessibility link, `.streamlit/config.toml`, and non-root `Dockerfile` (`7712da7`..`7474ae0`) | 94/94 passed, 97% coverage, `ruff` 0 errors |
| Phase 12D — Final verification | Done | Re-verified desktop/mobile UI, full tests + lint + secret scan, updated README/AGENTS/CONTEXT/PLAN, pushed `feat/ned-admission-assistant-upgrade` to `origin` | Ready for PR review |
| Maintenance & PR Prep | Done | Added `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `docs/DEPLOYMENT.md`, `docs/EVALUATION.md`, 4 non-intrusive regression test suites (111 total tests), PR/issue templates, and `.editorconfig` without changing application behavior or UI | 111/111 passed, `ruff` 0 errors, PR opened (unmerged) |
