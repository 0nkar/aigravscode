---
name: verify-change
description: >-
  Runs lint, formatting, test, and diff-hygiene checks before committing or
  finishing a task. Use when verifying edits or preparing a pull request.
---

# Verify Change

Run the repository's deterministic checks and inspect the diff before reporting work as complete.

## Steps

1. Run static lint and formatting checks:
   ```bash
   ruff check .
   black --check src/ tests/
   ```
2. Run the test suite:
   ```bash
   pytest tests/
   ```
3. Check `git status` and `git diff --staged` to confirm no `.env` files, hardcoded secrets, or debug leftovers are included.
4. If any check fails, fix the root cause and re-run from step 1.
