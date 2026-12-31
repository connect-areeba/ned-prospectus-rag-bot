FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Create non-root user for secure container runtime
RUN useradd --create-home --shell /bin/bash appuser

COPY requirements.txt pyproject.toml ./
COPY src ./src
RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install -e . --no-deps

COPY app.py ask.py retrieve.py ingest.py run_evaluation.py ocr_pipeline.py systemprompt.txt ./
COPY .streamlit ./.streamlit
COPY assets ./assets
COPY data/UGProspectus2025_ocr.txt ./data/UGProspectus2025_ocr.txt

# Pre-build offline BM25 index and manifest so cold start is instant
RUN python ingest.py --bm25-only && chown -R appuser:appuser /app

USER appuser
EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -m ned_assistant.health || exit 1

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
