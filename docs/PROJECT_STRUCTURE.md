# Project Structure

```text
ned-prospectus-rag-bot/
├── app.py                 # Streamlit chat UI, custom theme CSS, multi-turn query rewriter
├── ask.py                 # CLI QA pipeline injecting retrieved context into systemprompt.txt
├── retrieve.py            # Top-k cosine similarity retrieval with [Page N, Section X] formatting
├── ingest.py              # Table-to-row converter, structure-aware chunker, batched embedding indexer
├── vector_store.py        # Zero-dependency SQLite + NumPy persistent cosine vector store
├── ocr_pipeline.py        # Parallel pypdfium2 + Gemini Vision OCR pipeline (.cache/pages/)
├── run_evaluation.py      # 6-query end-to-end competition evaluation runner
├── test_retrieval.py      # Retrieval-only CLI verification script
├── test_connection.py     # Google AI Studio API key and model connectivity checker
├── fill_db.py             # Legacy ChromaDB/LangChain prototype script (unused by app.py)
├── systemprompt.txt       # Official competition system prompt template ({context} placeholder)
├── requirements.txt       # Python dependency manifest
├── .env.example           # Environment variable template (placeholder API key)
├── .gitignore             # Excludes .env, venv/, .cache/, chroma_db/, extra PDFs
├── readme.md              # Primary project overview and quick start
├── DEFENSE.md             # Competition oral defense script and technical summary
├── test_questions.md      # 5-category manual & adversarial evaluation guide
├── data/
│   ├── UGProspectus2025.pdf      # Official 122-page NED Undergraduate Prospectus 2025
│   └── UGProspectus2025_ocr.txt  # Consolidated 122-page OCR text
├── assets/                # SVG chat avatars (bot_icon.svg, student_icon.svg) and NED logos
├── docs/                  # Modular maintenance, architecture, setup, and operations guides
└── tests/                 # Non-intrusive regression and documentation validation tests
```
