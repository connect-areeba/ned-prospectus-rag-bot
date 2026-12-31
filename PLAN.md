# PLAN.md — Non-Functional Maintenance Plan (`maintenance/original-rag-bot`)

## Phase 1 — Repository Verification
- Confirm `main` at `8213531`, `feat/ned-admission-assistant-upgrade` at `a072925`, PR #1 open, and local noreply email configured.
- Branch `maintenance/original-rag-bot` directly from `main`.
- Create `AGENTS.md`, `CONTEXT.md`, and `PLAN.md`.

## Phase 2 — Documentation Improvements (Zero Code Changes)
- `docs/ARCHITECTURE.md` — Original system architecture and Mermaid pipeline diagram.
- `docs/RAG_PIPELINE.md` — End-to-end RAG flow (`retrieve.py`, `ask.py`, `app.py`, `systemprompt.txt`).
- `docs/DATASET_AND_OCR.md` — `UGProspectus2025.pdf` / `UGProspectus2025_ocr.txt`, +7 page offset, `ocr_pipeline.py`.
- `docs/RETRIEVAL_AND_EVALUATION.md` — Cosine similarity retrieval, table-to-row chunking, `test_retrieval.py`, `run_evaluation.py`.
- `docs/INSTALLATION.md` — Prerequisites, virtual environment, and installation steps.
- `docs/CONFIGURATION.md` — `.env` variables, API key protection, and model configuration.
- `docs/TROUBLESHOOTING.md` — Common setup, API, OCR cache, and Streamlit issues.
- `docs/EXAMPLE_QUESTIONS_AND_FAQ.md` — Grounded example queries and FAQs.
- `docs/KNOWN_LIMITATIONS.md` — Documented limitations of the original `8213531` implementation.
- `docs/DEPLOYMENT.md` — Local and Streamlit Community Cloud deployment steps.
- `docs/PROJECT_STRUCTURE.md` — Complete file-by-file map of the original repository.
- `docs/DEPENDENCIES.md` — Role of each dependency in `requirements.txt`.
- `docs/ONBOARDING.md` — Developer onboarding guide and maintenance checklists.
- `CONTRIBUTING.md`, `SECURITY.md`, and enhanced `readme.md` linking all guides with unofficial disclaimer.

## Phase 3 — Non-Functional Maintenance
- `tests/fixtures/sample_chunks.json` — Deterministic fixtures for regression tests.
- `tests/test_vector_store_regression.py` — Tests original `vector_store.LocalVectorStore`.
- `tests/test_ingest_regression.py` — Tests original `ingest.py` table parsing & chunking.
- `tests/test_prompt_and_ocr_regression.py` — Tests original `ask.py` prompt injection & `ocr_pipeline.py` page offset.
- `tests/test_docs_validation.py` — Validates Markdown links, headings, and absence of secrets.
- `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/documentation.md`, `.editorconfig`.

## Verification & PR
- Byte-for-byte `git diff 8213531` check on all protected files.
- Run `pytest`, secret scan, push `maintenance/original-rag-bot`, and open a separate maintenance PR against `main`.
