# Contributing

## Getting Started

1. Fork the repository and clone your fork
2. Set up your environment — see [SETUP.md](SETUP.md)
3. Create a feature branch: `git checkout -b feat/my-change`
4. Make your changes
5. Run checks (`npm run check`) before committing
6. Open a pull request against `main`

## Development Commands

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run all checks (lint, format check, tests)
ruff check .
black --check src/ tests/
pytest tests/

# Auto-format
black src/ tests/
```

## Commit Style

Use [Conventional Commits](https://www.conventionalcommits.org/):

| Prefix | When to use |
|--------|-------------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `refactor:` | Code change with no behavior change |
| `test:` | Adding or updating tests |
| `chore:` | Maintenance (deps, config, CI) |

Example: `feat: add retry logic to LLM provider`

## Code Standards

Formatting, import sorting, and lint checks (including PEP 8, Python 3.10+ idioms, `logging` over `print()`, and security checks) are configured in [`pyproject.toml`](pyproject.toml) and enforced by Ruff and Black.

- Never hardcode secrets or config values — use environment variables (`.env` / `.env.example`)
- Add tests for new functionality
- Update docs when changing behavior

## Reporting Issues

- Search existing issues before opening a new one
- Use the bug report or feature request templates
- For security issues, see [SECURITY.md](.github/SECURITY.md) — do not open a public issue

## Pull Request Checklist

- Linting passes (`ruff check .`)
- Formatting passes (`black --check src/ tests/`)
- Tests pass (`pytest tests/`)
- Documentation updated if behavior changed
- PR description explains what and why
