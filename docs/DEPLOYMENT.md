# Deployment Guide

## Local Production-Style Run

```bash
streamlit run app.py --server.port 8501 --server.headless true
```

Ensure `chroma_db/vector_store.db` has been built via `python ingest.py` and `.env` contains a valid `GEMINI_API_KEY`.

## Streamlit Community Cloud (Free Tier)

1. Connect the GitHub repository (`connect-areeba/ned-prospectus-rag-bot`) in Streamlit Community Cloud and select `app.py` as the entrypoint.
2. In **App Settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your_google_ai_studio_key"
   CHAT_MODEL = "gemini-3.5-flash-lite"
   EMBED_MODEL = "gemini-embedding-001"
   ```
3. Never commit `.env` or API keys to Git.
4. Ensure the vector store (`chroma_db/vector_store.db`) is available in the deployment environment (or generated during startup before serving traffic).
