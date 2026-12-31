# Contributing to NED AI Admission Assistant

Thank you for contributing to the **NED AI Admission Assistant** (`NED Undergraduate Prospectus 2025`).

## Development Setup

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements-dev.txt
pip install -e . --no-deps
```

## Engineering & Grounding Standards

1. **Strict Prospectus Grounding**: Never add hardcoded admission facts, deadlines, fees, or eligibility rules that are not verbatim in `data/UGProspectus2025.pdf` / `data/UGProspectus2025_ocr.txt`.
2. **Held-Out Evaluation Integrity**: Never tune glossary entries, prompts, or reranker weights against `eval/held_out_dataset.json`. Use `eval/dataset.json` for development iteration and keep `eval/held_out_dataset.json` strictly held out.
3. **Privacy & Secrets**: Never commit `.env`, API keys, or user PII. Configure your GitHub noreply email locally (`git config --local user.email "<id>+<login>@users.noreply.github.com"`) to respect GitHub email privacy (`GH007`).

## Quality Gates Before Pushing

```bash
ruff check src tests app.py ask.py retrieve.py ingest.py run_evaluation.py ocr_pipeline.py
pytest --cov=src/ned_assistant --cov-report=term-missing
```

## Commit & Pull Request Guidelines

- Use small, atomic [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `test:`, `docs:`, `perf:`, `chore:`, `ci:`, `build:`).
- When merging Pull Requests into `main`, use **Create a merge commit** or **Rebase and merge** (do **not** squash) so individual verified commits remain preserved in repository history.
