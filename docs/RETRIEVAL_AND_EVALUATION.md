# Retrieval & Evaluation Methodology

## Table Restructuring & Structure-Aware Chunking (`ingest.py`)

- **Table-to-Row Conversion (`parse_markdown_table_to_rows`)**: Markdown tables (including multi-page NED Regular `R-` and Self-Finance `SF-` seat distribution tables) are transformed into self-contained `Header: Value | ...` rows, carrying headers across consecutive continuation pages.
- **Structure-Aware Chunking (`chunk_document_structure_aware`)**: Splits pages on paragraph boundaries (`target_chars=1800`, `overlap_chars=350`) while tracking the active chapter/section heading via regex.
- **Embedding Cache (`embed_chunks_batched`)**: Computes a SHA-256 hash of each chunk's text and stores vectors in `.cache/embeddings_cache.json` to avoid redundant API calls on re-indexing.

## Vector Storage & Cosine Retrieval (`vector_store.py`, `retrieve.py`)

- `LocalVectorStore` stores `(id, document, metadata_json, embedding_json)` in SQLite (`chroma_db/vector_store.db`).
- Queries L2-normalize the query vector and stored matrix in NumPy and return the top-$k$ chunks ranked by cosine similarity.

## Evaluation Tools

1. **Retrieval-Only Verification (`test_retrieval.py`)**: Runs top-3 retrieval on 6 core competition queries (fees, seats, merit formula, CSE eligibility, Regular vs Self-Finance, and Bitcoin negative test) without LLM calls. Also accepts an ad-hoc query via CLI arguments:
   ```bash
   python test_retrieval.py "What are the hostel charges?"
   ```
2. **End-to-End Evaluation (`run_evaluation.py`)**: Executes `ask.ask_question()` on all 6 core queries and prints grounded answers with citations.
3. **Manual Judging & Adversarial Guide (`test_questions.md`)**: Documents 5 evaluation categories (in-document tables/fees/merit, unanswerable fallback triggers, false-premise corrections, out-of-scope refusals, and prompt-injection/jailbreak defense) plus a troubleshooting table.
