# AGENTS.md — Maintenance Guidelines for Original NED Prospectus RAG Bot

This branch (`maintenance/original-rag-bot`) performs **strictly non-functional documentation, regression testing, and repository maintenance** on top of the original `main` commit (`8213531`).

## Strict Preservation Rules

Never modify any of the following protected files (they must remain byte-for-byte identical to `8213531`):
- Application source code: `app.py`, `ask.py`, `retrieve.py`, `ingest.py`, `vector_store.py`, `ocr_pipeline.py`, `run_evaluation.py`, `test_connection.py`, `test_retrieval.py`, `fill_db.py`, `test.html`
- System prompt: `systemprompt.txt`
- Dependency & config templates: `requirements.txt`, `.env.example`, `.gitignore`
- Data & assets: `data/`, `assets/`, `chroma_db/`

## Git & Quality Rules

- Use local GitHub noreply email (`232432650+connect-areeba@users.noreply.github.com`).
- Make small, atomic Conventional Commits; never create empty, artificial, or backdated commits.
- Never rewrite existing history, merge into `main`, deploy, or modify PR #1 without explicit approval.
- Verify protected files with `git diff 8213531 -- <protected_paths>` and run `pytest` before pushing.
- Update `CONTEXT.md`, `PLAN.md`, and `AGENTS.md` after every completed phase.
