# Installation Guide

## Prerequisites

- **Python**: 3.10–3.12+ (64-bit recommended)
- **Google AI Studio API Key**: Free-tier compatible `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/)

## Step-by-Step Setup

```bash
git clone https://github.com/connect-areeba/ned-prospectus-rag-bot.git
cd ned-prospectus-rag-bot

# Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# Install project dependencies
pip install -r requirements.txt
# If running ocr_pipeline.py on scanned PDF pages:
pip install pypdfium2 Pillow
```

## Verify Installation

1. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` (see [CONFIGURATION.md](CONFIGURATION.md)).
2. Verify Gemini SDK connectivity:
   ```bash
   python test_connection.py
   ```
3. Build OCR cache (if `.cache/pages/` is not yet populated) and vector index:
   ```bash
   python ocr_pipeline.py
   python ingest.py
   ```
4. Launch the Streamlit UI at `http://localhost:8501`:
   ```bash
   streamlit run app.py
   ```
