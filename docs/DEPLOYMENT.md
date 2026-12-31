# Deployment & Operations Runbook

## 1. Environment Variables

Configure via `.env` (local) or platform Secrets (cloud). Never commit `.env`.

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | For LLM & dense search | *(none)* | Google AI Studio API key (free-tier compatible) |
| `CHAT_MODEL` | No | `gemini-3.5-flash-lite` | Primary Gemini generation model |
| `CHAT_FALLBACK_MODELS` | No | `gemini-3.8-flash,gemini-3.7-flash,gemini-3.5-flash` | Ordered fallback models |
| `EMBED_MODEL` | No | `gemini-embedding-001` | Dense embedding model |
| `TOP_K` | No | `5` | Number of retrieved prospectus chunks |
| `RATE_LIMIT_MAX_REQUESTS` | No | `20` | Per-session requests per window |
| `RATE_LIMIT_WINDOW_SECONDS` | No | `60` | Rate-limit sliding window |

## 2. Health Verification

```bash
python -m ned_assistant.health
```

- Exit code `0`: `healthy` (BM25 + dense vector index + API key) or `degraded` (BM25 offline fallback ready).
- Exit code `1`: `unindexed` — run `python ingest.py --bm25-only` (offline) or `python ingest.py` (full hybrid).

## 3. Docker Deployment

```bash
docker build -t ned-admission-assistant .
docker run -d -p 8501:8501 --name ned-bot -e GEMINI_API_KEY="your_key" ned-admission-assistant
```

The container pre-builds the offline BM25 index during image build, runs as non-root `appuser`, and includes a `HEALTHCHECK` calling `python -m ned_assistant.health`.

## 4. Re-Indexing When a New Prospectus Releases

1. Place the new prospectus PDF/OCR text in `data/` and update `PROSPECTUS_YEAR` if needed.
2. Run `python ocr_pipeline.py --garbled-only` to recover any rotated landscape tables.
3. Run `python ingest.py` — `chroma_db/index_manifest.json` updates automatically, and running processes detect the updated `mtime_ns` and reload indexes without downtime.
