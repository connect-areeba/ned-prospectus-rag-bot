# Known Limitations

1. **Single Prospectus Year (2025)**: Grounded exclusively in `data/UGProspectus2025.pdf`. Postgraduate programmes (MS/PhD) and policy, fee, or schedule updates for subsequent admission cycles are not covered.
2. **Local Index Not Pre-Packaged in Git**: `.cache/` and `chroma_db/vector_store.db` are git-ignored; fresh clones must run `ocr_pipeline.py` (or populate `.cache/pages/`) and `ingest.py` before querying.
3. **Dense-Only Retrieval**: `retrieve.py` relies solely on `gemini-embedding-001` cosine similarity; if the embedding API is unreachable or rate-limited, retrieval cannot fall back to lexical search.
4. **Per-Query SQLite Reload**: `vector_store.py` reads and JSON-parses all stored embeddings from SQLite on each query rather than caching the normalized matrix in memory.
5. **Free-Tier API Quotas**: Google AI Studio free-tier RPM/TPM limits may throttle first-time 122-page OCR or full chunk embedding; disk caches allow resuming after rate-limit resets.
6. **Unofficial Status**: Cannot check individual application status, predict merit cutoffs, or make admission decisions.
