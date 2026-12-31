# RAG Pipeline Explanation

## End-to-End Query Lifecycle

1. **Input & Multi-Turn Query Rewriting (`app.py`)**:
   - In the Streamlit UI, `build_standalone_query()` passes up to the last 4 conversation turns (`chat_history[-4:]`) and the latest user message to Gemini to rewrite pronouns or follow-up questions (e.g., *"What about self-finance?"*) into a standalone search query.
   - In the CLI (`ask.py`), the user's question is passed directly to `retrieve(question, k=4)`.
2. **Dense Vector Retrieval (`retrieve.py`)**:
   - `embed_query()` calls `client.models.embed_content(model=EMBED_MODEL, contents=query)` using `gemini-embedding-001`.
   - `LocalVectorStore.query(query_vec, top_k=k)` computes normalized cosine similarity across all stored chunks in `chroma_db/vector_store.db` using NumPy.
   - Each retrieved chunk is formatted with its printed prospectus page and detected section header: `[Page N, Section X]`.
3. **Strict Context Injection (`ask.py`, `app.py`, `systemprompt.txt`)**:
   - `systemprompt.txt` is loaded without modification and populated strictly via `template.replace("{context}", retrieved_context)`.
   - The prompt enforces grounding (`<knowledge_rules>`), scope boundaries (`<scope>`), calm senior-student tone (`<tone>`), difficult-user handling (`<difficult_users>`), and prompt-injection defense (`<security>`).
4. **Answer Generation & Failover**:
   - `app.py` (`temperature=0.0`, `TOP_K=5`) and `ask.py` (`temperature=0.1`, `k=4`) iterate through an ordered list of Gemini models (`CHAT_MODEL` followed by fallback models) until a model succeeds.
