# aigravscode

A Python 3.10+ multi-stack starter template designed around **lean AI context and deterministic guardrails** for both **Antigravity** and **Claude Code**.

[![Python CI](https://github.com/0nkar/aigravscode/actions/workflows/python-ci.yml/badge.svg)](https://github.com/0nkar/aigravscode/actions/workflows/python-ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **For AI agents** — see [`AGENTS.md`](AGENTS.md) (and [`CLAUDE.md`](CLAUDE.md) for Claude Code).  
> **For developers** — see [`SETUP.md`](SETUP.md) for environment setup instructions.

## Features

- **Lean context, zero prose bloat** — concise root [`AGENTS.md`](AGENTS.md) + [`CLAUDE.md`](CLAUDE.md) with repo-specific boundaries and verification steps only
- **Deterministic guardrails** — cross-harness `PreToolUse` safety checks (`.env` protection, secret-write blocking, destructive command guards) and `Stop` verification hooks in [`.agent/hooks/`](.agent/hooks/)
- **Deny rules & OS sandboxing** — [`.claude/settings.json`](.claude/settings.json) enables Bash sandboxing and deterministic `permissions.deny` rules
- **Automated code checks** — Ruff (`E`, `F`, `I`, `UP`, `B`, `T20`, `S`), Black, and pytest configured in [`pyproject.toml`](pyproject.toml) and [`package.json`](package.json)
- **Modular skills** — on-demand workflow runbooks under [`.agent/skills/`](.agent/skills/)
- **CI/CD included** — GitHub Actions workflow with lint, formatting, test coverage, and build jobs

## Quick Start

```bash
git clone https://github.com/0nkar/aigravscode.git
cd aigravscode

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
```

## Usage

```bash
# Run
python -m aigravscode.main

# Test
pytest tests/

# Lint & Format Check
ruff check .
black --check src/ tests/
```

Or use the npm wrapper:

```bash
npm run start
npm test
npm run lint
npm run format:check
npm run check
```

## Project Structure

```
aigravscode/
├── AGENTS.md                        # Lean project briefing for AI agents
├── CLAUDE.md                        # Claude Code entry point (@AGENTS.md)
├── .agent/
│   ├── hooks/
│   │   ├── guard.py                 # PreToolUse safety guardrail (Antigravity + Claude)
│   │   └── verify_on_stop.py        # Stop hook running ruff & pytest on .py edits
│   ├── hooks.json                   # Antigravity lifecycle hooks config
│   ├── skills/
│   │   └── verify-change/SKILL.md   # Modular verification skill
│   └── MEMORY.md                    # Durable project decisions & constraints
├── .claude/
│   └── settings.json                # Claude Code sandbox, deny rules, and hooks
├── .github/
│   ├── workflows/python-ci.yml      # GitHub Actions CI/CD
│   └── ISSUE_TEMPLATE/              # Bug and feature request templates
├── src/aigravscode/                 # Minimal Python package stubs
│   ├── __init__.py
│   ├── main.py                      # Entry point
│   ├── agent.py                     # Agent interface stub
│   ├── config.py                    # Environment-based configuration
│   ├── llm.py                       # LLM provider protocol & stub
│   └── utils.py                     # Logging helper
├── tests/                           # Test suite (smoke + hook guardrails)
│   ├── __init__.py
│   ├── test_smoke.py
│   └── test_hooks.py
├── docs/                            # Project documentation
├── examples/                        # Usage examples
├── .env.example                     # Environment variable template
├── pyproject.toml                   # Python packaging, Ruff, Black, and pytest config
├── requirements.txt                 # Runtime dependencies
├── package.json                     # npm tooling wrapper
├── CONTRIBUTING.md                  # Contribution guidelines
├── SETUP.md                         # Detailed setup guide
└── LICENSE                          # MIT License
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and feature requests go through [GitHub Issues](https://github.com/0nkar/aigravscode/issues).

## License

MIT — see [LICENSE](LICENSE).
