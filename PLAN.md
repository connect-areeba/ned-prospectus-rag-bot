# PLAN.md — NED AI Admission Assistant Upgrade Roadmap

## Target Architecture

```text
ned-prospectus-rag-bot/
├── app.py                          # Responsive Streamlit UI (thin presentation layer)
├── ask.py                          # Backward-compatible CLI QA entrypoint
├── retrieve.py                     # Backward-compatible retrieval CLI/module
├── ingest.py                       # Backward-compatible ingestion CLI
├── run_evaluation.py               # Reproducible RAG evaluation runner
├── vector_store.py                 # Compatibility wrapper over src/ned_assistant/retrieval/vector_store.py
├── ocr_pipeline.py                 # Gemini Vision OCR pipeline for scanned/rotated pages
├── systemprompt.txt                # Official grounded system prompt template
├── pyproject.toml                  # Project metadata, ruff, pytest configuration
├── requirements.txt                # Lean, reproducible runtime dependencies
├── requirements-dev.txt            # Testing, linting, and dev tooling
├── src/
│   └── ned_assistant/
│       ├── config.py               # Pydantic settings & environment validation
│       ├── logging_utils.py        # Structured logging & secret redaction
│       ├── exceptions.py           # Domain-specific exception hierarchy
│       ├── ingestion/
│       │   ├── loader.py           # OCR text, JSON cache, and PDF page loader
│       │   ├── tables.py           # Markdown & whitespace table parser + rotated-page detector
│       │   ├── chunker.py          # Structure-aware chunker with page/section metadata & dedupe
│       │   ├── validator.py        # Prospectus extraction & coverage validator
│       │   └── pipeline.py         # End-to-end ingestion orchestrator
│       ├── retrieval/
│       │   ├── vector_store.py     # Cached SQLite + NumPy cosine vector store
│       │   ├── bm25_index.py       # Persistent BM25 lexical index
│       │   ├── normalizer.py       # English + Roman Urdu query normalization & expansion
│       │   ├── reranker.py         # Lexical/exact-code/section-aware reranker
│       │   └── hybrid.py           # Hybrid RRF retriever with confidence & ambiguity signals
│       ├── generation/
│       │   ├── llm_client.py       # Resilient Gemini client with model fallback & retry
│       │   ├── citations.py        # Structured citation extractor & validator
│       │   ├── grounding.py        # Unsupported-claim guard & prospectus-year notice logic
│       │   └── qa_engine.py        # End-to-end RAG answer generator
│       ├── bilingual/
│       │   ├── language.py         # English / Roman Urdu / mixed language detector
│       │   └── glossary.py         # Roman Urdu <-> NED admission terminology mapping
│       ├── domain/
│       │   └── guides.py           # Source-grounded quick guides (programs, eligibility, fees, docs, procedures, FAQs)
│       ├── security/
│       │   ├── guardrails.py       # Prompt injection detection, input validation, PII redaction
│       │   └── rate_limit.py       # Sliding-window per-session rate limiter
│       └── evaluation/
│           ├── dataset.py          # Reproducible evaluation dataset loader
│           ├── metrics.py          # Retrieval (Recall@k, MRR, NDCG), citation, refusal, grounding metrics
│           └── runner.py           # Baseline vs upgraded evaluation harness
├── eval/
│   ├── dataset.json                # Curated evaluation queries (EN, Roman Urdu, ambiguous, unanswerable)
│   └── results/                    # Recorded baseline & upgraded benchmark outputs
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   └── e2e/
├── docs/
│   └── screenshots/                # Desktop & mobile UI screenshots
└── .github/workflows/ci.yml        # Automated lint + test CI
```

## Phase Breakdown & Granular Commit Plan

- **Phase 0 — Context recovery & audit**: Create dev branch, add `AGENTS.md`, `CONTEXT.md`, `PLAN.md`, establish baseline tests.
- **Phase 1 — Engineering foundations**: Remove dead files (`test.html`, `fill_db.py`), update `.gitignore`, add `pyproject.toml`, clean `requirements.txt` & `requirements-dev.txt`, fix `.env.example`, create `src/ned_assistant/` config, logging, and exception modules.
- **Phase 2 — Document ingestion**: Unified OCR/PDF loader, page-offset verification, improved table parser, rotated-page detection & recovery, structure-aware chunking with duplicate detection, extraction validator, and persisted clean index.
- **Phase 3 — Retrieval engine**: In-memory cached SQLite+NumPy vector store, BM25 lexical index, Reciprocal Rank Fusion (RRF), query normalizer, metadata/exact-code reranker, and ambiguity/out-of-domain scoring.
- **Phase 4 — Answer generation**: Centralized Gemini client, structured citation cards & verification, unsupported-claim guard, uncertainty messaging, and prospectus-year staleness notice.
- **Phase 5 — Bilingual support**: Language detection (English, Roman Urdu, Mixed), Roman Urdu admission glossary & query normalization, grounded bilingual response verification.
- **Phase 6 — Admission assistant features**: Source-grounded guides for degree programs, eligibility, required documents, admission procedures, fees, and FAQs with prospectus year labeling.
- **Phase 7 — User interface**: Responsive, accessible Streamlit UI with suggested questions, citation cards, copy-response button, clear conversation, loading & error states, and unofficial assistant disclaimer.
- **Phase 8 — Security & reliability**: Prompt injection defense, input validation, PII warning/redaction, sliding-window rate limiter, secret protection, and graceful API-failure fallback.
- **Phase 9 — RAG evaluation**: Curated evaluation dataset + reproducible metrics harness measuring baseline (dense/lexical) vs upgraded (hybrid + rerank + bilingual) performance.
- **Phase 10 — Testing & optimization**: Comprehensive unit, integration, retrieval regression, and E2E tests; performance benchmarks; responsive UI verification; GitHub Actions CI.
- **Phase 11 — Documentation & release readiness**: Professional `README.md` with Mermaid architecture diagrams, evaluation tables, desktop/mobile screenshots, deployment guide, limitations, and unofficial disclaimer.
- **Phase 12A — Git privacy remediation**: Configure GitHub noreply email locally, back up dev branch, remediate author/committer emails on unpublished dev commits only, verify tree equality and zero secrets, push to `origin`.
- **Phase 12B/12C — Advanced quality improvements**:
  - Increase test coverage from 87% toward >=95% (`llm_client.py`, `pipeline.py`, `qa_engine.py`, `runner.py`, `language.py`, `loader.py`, `tables.py`, `hybrid.py`, `citations.py`, `grounding.py`).
  - Document version management (`index_manifest.json`) & file-mtime automatic cache invalidation.
  - Roman Urdu spelling/typo normalizer & offline heuristic multi-turn conversation resolver.
  - Numeric claim grounding verifier & Gemini API circuit breaker.
  - Independent 24-case held-out evaluation dataset (`eval/held_out_dataset.json`) + benchmark reporting.
  - Startup health diagnostics (`ned_assistant.health`), UI accessibility enhancements, `.streamlit/config.toml`, and `Dockerfile`.
- **Phase 12D — Final verification**: Complete test/lint/secret scan, dev vs held-out RAG comparison, desktop/mobile screenshots, and remote push.
- **Maintenance & PR Preparation**: Governance/operations docs (`CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `docs/DEPLOYMENT.md`, `docs/EVALUATION.md`), non-intrusive regression test suites, GitHub PR/issue templates, `.editorconfig`, and commit-preserving PR creation (unmerged).
