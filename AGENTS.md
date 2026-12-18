# AGENTS.md

## Project Intent

**aigravscode** is a Python 3.10+ multi-stack starter template configured for both Antigravity and Claude Code.
The modules under `src/aigravscode/` are intentional minimal stubs defining package boundaries — do not implement speculative business logic unless asked.

## Verification (Definition of Done)

Run all checks before declaring work complete (enforced automatically by `.agent/hooks/verify_on_stop.py` when `.py` files change):

```bash
ruff check .
black --check src/ tests/
pytest tests/
# or: npm run check
```

## Architecture & Change Boundaries

- **Protected paths** (ask before modifying or weakening): `.agent/hooks/`, `.agent/hooks.json`, `.claude/settings.json`, `.env.example`, `.github/workflows/`.
- **Feature / volatile paths**: `src/aigravscode/`, `tests/`, `docs/`, `examples/`.
- Secrets belong in `.env` (never committed); reads/edits to `.env*` files (except `.env.example`) and hardcoded key literals are blocked by harness guardrails.

## Non-Obvious Conventions

- **Commits**: Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
- **Logging**: Use `logging` instead of `print()` in Python source (enforced by Ruff `T20`).
- **Formatting & lint**: Enforced by Ruff and Black via `pyproject.toml`; do not duplicate tool rules in prose.
- **Project memory**: Record durable architectural decisions and discovered constraints in `.agent/MEMORY.md`.

## Modular Skills

Workflow runbooks live under `.agent/skills/<name>/SKILL.md` (loaded on demand):

- `verify-change`: Pre-commit verification and diff hygiene check.
