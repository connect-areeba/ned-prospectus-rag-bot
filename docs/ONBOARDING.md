# Developer Onboarding & Maintenance Checklist

## Quick Onboarding

1. Read [readme.md](../readme.md), [docs/ARCHITECTURE.md](ARCHITECTURE.md), and [docs/PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).
2. Follow [docs/INSTALLATION.md](INSTALLATION.md) and [docs/CONFIGURATION.md](CONFIGURATION.md).
3. Run the non-intrusive regression & documentation test suite:
   ```bash
   pytest -v
   ```
4. Review [test_questions.md](../test_questions.md) before evaluating live RAG responses.

## Routine Maintenance Checklist

- [ ] Verify `systemprompt.txt` still contains the `{context}` placeholder and has not been accidentally altered.
- [ ] Run `python test_connection.py` when Google AI Studio updates Gemini model IDs.
- [ ] Run `pytest -v` after any documentation or test-suite update to validate Markdown links and regression invariants.
- [ ] Confirm `.env`, `.cache/`, and local `chroma_db/vector_store.db` remain untracked (`git status`).
- [ ] Use your GitHub noreply email locally (`git config --local user.email`) before committing.
