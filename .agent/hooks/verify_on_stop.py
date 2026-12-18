"""Deterministic Stop hook running ruff and pytest when Python files changed."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

MAX_OUTPUT_CHARS = 1500


def _allow_stop_payload(harness: str) -> int:
    """Emit an allow-stop response for the active harness and exit 0."""
    if harness == "antigravity":
        sys.stdout.write(json.dumps({"decision": "stop"}) + "\n")
    return 0


def _block_stop_payload(harness: str, reason: str) -> int:
    """Emit a continue/block response with failure details and exit 0."""
    decision = "continue" if harness == "antigravity" else "block"
    sys.stdout.write(json.dumps({"decision": decision, "reason": reason}) + "\n")
    return 0


def should_skip_verification(payload: dict[str, Any], harness: str) -> bool:
    """Return True if loop-prevention flags or termination reason require stopping."""
    if harness == "claude":
        return bool(payload.get("stop_hook_active"))

    if payload.get("continuationActive"):
        return True
    reason = payload.get("terminationReason", "NO_TOOL_CALL")
    return reason != "NO_TOOL_CALL"


def _has_changed_python_files(repo_root: Path) -> bool:
    """Return True when git status shows modified or untracked .py files."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False

    if proc.returncode != 0:
        return False

    for line in proc.stdout.splitlines():
        path_part = line[3:].strip().strip('"') if len(line) > 3 else ""
        if path_part.endswith(".py"):
            return True
    return False


def _find_tool(repo_root: Path, name: str) -> str | None:
    """Locate a CLI tool in the project .venv or on PATH."""
    candidates = (
        repo_root / ".venv" / "Scripts" / f"{name}.exe",
        repo_root / ".venv" / "bin" / name,
    )
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which(name)


def _run_checks(repo_root: Path) -> str | None:
    """Run available ruff and pytest checks; return combined failure output or None."""
    checks: list[tuple[str, list[str]]] = []
    if ruff := _find_tool(repo_root, "ruff"):
        checks.append(("ruff", [ruff, "check", "."]))
    if pytest := _find_tool(repo_root, "pytest"):
        checks.append(("pytest", [pytest, "tests/"]))

    if not checks:
        return None

    failures: list[str] = []
    for label, cmd in checks:
        try:
            proc = subprocess.run(
                cmd,
                cwd=repo_root,
                capture_output=True,
                text=True,
                timeout=45,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            failures.append(f"[{label}] execution error: {exc}")
            continue

        if proc.returncode != 0:
            output = (proc.stdout + "\n" + proc.stderr).strip()
            failures.append(f"[{label} failed]\n{output}")

    if not failures:
        return None

    combined = "Verification failed:\n" + "\n\n".join(failures)
    if len(combined) > MAX_OUTPUT_CHARS:
        return combined[: MAX_OUTPUT_CHARS - 14] + "\n...[truncated]"
    return combined


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for Stop verification hook."""
    parser = argparse.ArgumentParser(description="Stop hook verification runner.")
    parser.add_argument(
        "--harness",
        choices=("antigravity", "claude"),
        default="antigravity",
    )
    parsed = parser.parse_args(argv)

    raw_stdin = sys.stdin.read()
    try:
        payload = json.loads(raw_stdin) if raw_stdin.strip() else {}
    except json.JSONDecodeError:
        return _allow_stop_payload(parsed.harness)

    if not isinstance(payload, dict):
        return _allow_stop_payload(parsed.harness)

    if should_skip_verification(payload, parsed.harness):
        return _allow_stop_payload(parsed.harness)

    cwd_raw = payload.get("cwd")
    repo_root = (
        Path(cwd_raw)
        if isinstance(cwd_raw, str) and cwd_raw.strip()
        else Path(__file__).resolve().parents[2]
    )

    if not _has_changed_python_files(repo_root):
        return _allow_stop_payload(parsed.harness)

    if failure_msg := _run_checks(repo_root):
        return _block_stop_payload(parsed.harness, failure_msg)

    return _allow_stop_payload(parsed.harness)


if __name__ == "__main__":
    raise SystemExit(main())
