# Environment & API Configuration Guide

All scripts load configuration from a local `.env` file via `python-dotenv`. **Never commit `.env` or hardcode API keys.**

## Environment Variables

| Variable | Required | Default in Code | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | **Yes** | *(none)* | Google AI Studio API key used by `google.genai.Client()`. |
| `CHAT_MODEL` | No | `gemini-3.8-flash` | Primary Gemini model used by `app.py` and `ask.py`. |
| `EMBED_MODEL` | No | `gemini-embedding-001` | Embedding model used by `ingest.py` and `retrieve.py`. |
| `OCR_MODEL` | No | `gemini-3.5-flash-lite` | Vision model used by `ocr_pipeline.py` for scanned PDF OCR. |

## Creating `.env`

```bash
# Windows PowerShell / CMD:
copy .env.example .env

# Linux / macOS:
cp .env.example .env
```

Example `.env`:
```env
GEMINI_API_KEY=your_actual_google_ai_studio_key
CHAT_MODEL=gemini-3.5-flash-lite
EMBED_MODEL=gemini-embedding-001
OCR_MODEL=gemini-3.5-flash-lite
```

## Verifying Active Models

Run `python test_connection.py` to list available Gemini Flash and Embedding models for your API key and confirm both generation and embedding endpoints respond.
