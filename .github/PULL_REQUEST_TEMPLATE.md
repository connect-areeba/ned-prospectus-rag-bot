## Summary

<!-- Briefly describe what this pull request changes and why. -->

## Verification Checklist

- [ ] `ruff check src tests app.py ask.py retrieve.py ingest.py run_evaluation.py ocr_pipeline.py` passes with 0 errors
- [ ] `pytest --cov=src/ned_assistant` passes with no regressions
- [ ] No secrets, `.env` files, or PII committed
- [ ] `eval/held_out_dataset.json` was not used for tuning
- [ ] `CONTEXT.md`, `PLAN.md`, and `AGENTS.md` updated where applicable

## Merge Strategy Reminder

Please merge using **Create a merge commit** or **Rebase and merge** (do **not** squash) so individual verified commits remain preserved in repository history.
