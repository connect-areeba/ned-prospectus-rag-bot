# NED AI Admission Assistant (Undergraduate Prospectus 2025)

> **Unofficial Student-Built Assistant Disclaimer:** This application is an independent, unofficial student-built AI assistant for prospective students, parents, and applicants of NED University of Engineering & Technology (Karachi, Pakistan). It is **not affiliated with or endorsed by NED University**, cannot make admission decisions or check application status, and is grounded exclusively in the **NED Undergraduate Prospectus 2025**. Admission policies, fees, seat quotas, and schedules may change for later admission cycles—always verify with the official [NED Admissions Office](https://www.neduet.edu.pk/admission).

---

## Highlights & Capabilities

- **Strict Grounding & Verified Page Citations**: Every factual claim is retrieved from `data/UGProspectus2025.pdf` (122 pages, printed page offset `pdf_page - 7` for `p >= 8`), presented with structured **Source Citation Cards**, and post-checked against retrieved chunks to prevent invented page numbers.
- **Hybrid Retrieval + Reranking**: Combines cached SQLite + NumPy cosine similarity (`gemini-embedding-001`) with a persistent BM25 lexical index (`rank-bm25`) via Reciprocal Rank Fusion (RRF) and exact-code/section reranking (`R-1(a)`, `SF-6`, `4.4.1`, `Rs. 51,930`). Automatically degrades to offline BM25 if embedding APIs are unavailable.
- **Bilingual Support (English & Roman Urdu)**: Detects English, Roman Urdu, and mixed code-switched queries, expanding Roman Urdu admission terminology (`dakhla`, `kagazat`, `tareeqa`, `wapis`, `BCIT`, `TIEST`) to canonical prospectus terms while replying in the user's language.
- **Structured Admission Guides (2025)**: Built-in quick-reference guides for Degree Programs, Eligibility Criteria, Required Documents, Admission Procedures & Merit, Fee Structure & Refund Policy, and Bilingual FAQs.
- **Security & Reliability Guardrails**: Prompt-injection & prompt-extraction screening, PII detection (CNIC, card numbers, passwords) with log redaction, input length validation, per-session sliding-window rate limiting, and graceful excerpt fallback on LLM outages.
- **Responsive & Accessible Streamlit UI**: Desktop and mobile layouts, keyboard focus rings, bilingual suggested questions, copy-response buttons, conversation history, clear-chat control, and raw chunk inspection.

---

## System Architecture

```mermaid
flowchart TD
    PDF["UGProspectus2025.pdf (122 pages) + OCR Text"] --> LOADER["Unified Page Loader & Garbled-Page Detector"]
    LOADER --> OCR["Targeted Gemini Vision OCR (Rotated Tables)"]
    OCR --> TABLES["Table-to-Row Converter & Fee Line Normalizer"]
    TABLES --> CHUNKER["Structure-Aware Chunker + SHA-256 Deduplicator"]
    CHUNKER --> VALIDATOR["Source Prospectus Validator"]
    VALIDATOR --> BM25["Persistent BM25 Lexical Index"]
    VALIDATOR --> VEC["Cached SQLite + NumPy Vector Store"]

    USER["User Query (English / Roman Urdu / Mixed)"] --> SEC["Security Guardrails: Validation, PII, Injection, Rate Limit"]
    SEC --> NORM["Bilingual Language Detector & Glossary Expander"]
    NORM --> HYBRID["Hybrid RRF Retriever (Dense + BM25) + Exact-Code Reranker"]
    BM25 --> HYBRID
    VEC --> HYBRID
    HYBRID --> PROMPT["systemprompt.txt (Exact str.replace Context Injection)"]
    PROMPT --> LLM["Resilient Gemini Client (Model Fallback + Retry)"]
    LLM --> POST["Grounding Post-Check & Citation Verifier"]
    POST --> UI["Responsive Streamlit UI + CLI (ask.py)"]
```

---

## Screenshots

### Desktop View (`1280x900`)
![Desktop UI](docs/screenshots/desktop_ui.png)

### Mobile View (`430x900`)
![Mobile UI](docs/screenshots/mobile_ui.png)

---

## Installation & Quick Start

### 1. Prerequisites
- Python 3.11 or 3.12+
- A free-tier Google AI Studio API key (`GEMINI_API_KEY`) for dense embeddings and Gemini Flash generation (BM25 lexical search and all automated tests work offline without an API key).

### 2. Clone & Install Dependencies
```bash
git clone https://github.com/connect-areeba/ned-prospectus-rag-bot.git
cd ned-prospectus-rag-bot
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
pip install -e . --no-deps
```

### 3. Configure Environment
```bash
copy .env.example .env   # Windows
# cp .env.example .env   # Linux / macOS
```
Set `GEMINI_API_KEY` inside `.env`. Never commit `.env` or expose your key.

### 4. Build the Hybrid Search Index
```bash
# Optional: re-OCR any rotated landscape table pages via Gemini Vision
python ocr_pipeline.py --garbled-only

# Build both BM25 lexical index and Gemini dense vector store
python ingest.py

# Or build the offline BM25 index only (zero API calls):
python ingest.py --bm25-only
```

### 5. Launch the Assistant
```bash
# Interactive Streamlit Web UI (http://localhost:8501)
streamlit run app.py

# CLI Question Answering (English or Roman Urdu)
python ask.py "What is the merit formula for undergraduate admissions?"
python ask.py "BCIT ki admission aur semester fees kitni hai?"
```

---

## RAG Evaluation Results

Measured reproducibly against `eval/dataset.json` (**22 curated cases** covering English factual queries, Roman Urdu & mixed queries, ambiguous queries, and unanswerable/out-of-scope queries) using `python run_evaluation.py`:

| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `baseline_raw_bm25` | 68.4% | 0.605 | 88.2% | 76.9% | 50.0% | 0.0% | 0.0% | 30.4 |
| `upgraded_bilingual_bm25_rerank` | **94.7%** | **0.803** | **100.0%** | 92.3% | **100.0%** | **100.0%** | **100.0%** | 31.2 |
| `baseline_dense_only` | 100.0% | 0.903 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 688.4 |
| `upgraded_hybrid_rrf_rerank` | **100.0%** | **0.899** | **100.0%** | **100.0%** | **100.0%** | **100.0%** | **100.0%** | 499.7 |

### Held-Out Generalization Set (`eval/held_out_dataset.json`, 24 unseen cases)

Evaluated via `python run_evaluation.py --held-out` without tuning glossary or reranker weights to these unseen cases (including Roman Urdu spelling variants like `feesein`, `daakhla`, `kaghazat`, `scholership`):

| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `baseline_raw_bm25` | 76.2% | 0.652 | 83.3% | 80.0% | 66.7% | 0.0% | 0.0% | 10.5 |
| `upgraded_bilingual_bm25_rerank` | **90.5%** | **0.684** | **92.9%** | 86.7% | **100.0%** | **100.0%** | **100.0%** | 11.1 |
| `baseline_dense_only` | 95.2% | 0.740 | 95.2% | 93.3% | 100.0% | 100.0% | 100.0% | 731.7 |
| `upgraded_hybrid_rrf_rerank` | **95.2%** | **0.857** | **100.0%** | **93.3%** | **100.0%** | **100.0%** | **100.0%** | 652.5 |

Full per-case results are saved in `eval/results/benchmark_summary.json`, `eval/results/benchmark_report.md`, and `eval/results_held_out/benchmark_report.md`.

---

## Testing, Linting & CI

```bash
pip install -r requirements-dev.txt
ruff check src tests app.py ask.py retrieve.py ingest.py run_evaluation.py ocr_pipeline.py
pytest --cov=src/ned_assistant --cov-report=term-missing
```

GitHub Actions CI (`.github/workflows/ci.yml`) automatically runs `ruff` linting and the full unit, integration, retrieval regression, and end-to-end test suite on every push and pull request.

---

## Known Limitations

- **Prospectus Year Scope**: Grounded strictly in the **NED Undergraduate Prospectus 2025**. Postgraduate (MS/PhD) admissions and future-year policy or fee revisions are not covered.
- **Free-Tier Rate Limits**: Google AI Studio free-tier embedding quotas (30,000 tokens/minute) throttle full first-time vector indexing; `ingest.py` caches embeddings to `.cache/embeddings_cache.json` and backs off automatically.
- **In-Memory Rate Limiter**: Per-session rate limiting is in-memory per process; multi-replica public deployments should back rate limiting with Redis or an API gateway.

---

## Deployment Notes

### Option A — Streamlit Community Cloud (Free Tier)
1. Push your verified branch and connect the repository in Streamlit Community Cloud.
2. Set `GEMINI_API_KEY` (and optional `CHAT_MODEL`) in Streamlit Secrets — never commit `.env`.
3. Run `python ingest.py --bm25-only` (or pre-populate `chroma_db/`) during startup if no persistent disk volume is attached.

### Option B — Docker Container (Non-Root + Built-In Healthcheck)
```bash
docker build -t ned-admission-assistant .
docker run -p 8501:8501 -e GEMINI_API_KEY="your_key" ned-admission-assistant
```
Verify readiness locally at any time with:
```bash
python -m ned_assistant.health
```
