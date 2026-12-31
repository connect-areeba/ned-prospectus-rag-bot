# Contributing Guidelines

Thank you for contributing to the **NED Undergraduate Prospectus 2025 RAG Bot**.

## Grounding & Preservation Standards

- Never fabricate NED University fees, seat counts, deadlines, or eligibility rules; all facts must come from `data/UGProspectus2025.pdf`.
- Keep `systemprompt.txt` intact and preserve exact `str.replace("{context}", ...)` context injection.
- Never commit `.env`, API keys, or personal data (CNICs, passwords, application numbers).

## Git & Pull Request Workflow

1. Configure your GitHub noreply email locally:
   ```bash
   git config --local user.email "<id>+<login>@users.noreply.github.com"
   ```
2. Branch from `main` and make small, atomic [Conventional Commits](https://www.conventionalcommits.org/) (`docs:`, `test:`, `chore:`, `fix:`, `feat:`).
3. Run `pytest -v` before pushing to verify regression and documentation checks pass.
4. Preserve individual verified commits when merging PRs (prefer **Create a merge commit** or **Rebase and merge**).
