"""Deterministic PreToolUse safety guardrail for Antigravity and Claude Code."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import PurePosixPath
from typing import Any

SAFE_ENV_TEMPLATES = frozenset({".env.example", ".env.sample", ".env.template"})
PLACEHOLDER_HINTS = (
    "example",
    "dummy",
    "changeme",
    "placeholder",
    "your_",
    "test_",
    "xxxx",
)

SHELL_TOOLS = frozenset({"run_command", "bash"})
FILE_WRITE_TOOLS = frozenset({"write_file", "edit_file", "write", "edit", "multiedit"})
PATH_ARG_KEYS = ("Path", "TargetFile", "AbsolutePath", "file_path", "path")
COMMAND_ARG_KEYS = ("CommandLine", "command")

ENV_CMD_PATTERN = re.compile(
    r"(?:^|[\s\"'`=;/\\])(\.env(?:\.[A-Za-z0-9_-]+)?)(?=$|[\s\"'`;|&>])",
    re.IGNORECASE,
)

DESTRUCTIVE_CMD_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*\s+(?:/\s*$|/\*|~|\$HOME|\*)"),
        "Blocked irreversible recursive delete command.",
    ),
    (
        re.compile(r"\brm\s+-[a-zA-Z]*[fF][a-zA-Z]*\s+-[a-zA-Z]*[rR]\s+(?:/|~|\*)"),
        "Blocked irreversible recursive delete command.",
    ),
    (
        re.compile(r"\bgit\s+push\b.*(?:\s--force\b|\s-f(?:\s|$))"),
        "Blocked forced git push; confirm explicitly with the user if intended.",
    ),
    (
        re.compile(r"\bgit\s+reset\b.*\s--hard(?:\s|$)"),
        "Blocked destructive git reset --hard.",
    ),
)

SECRET_TOKEN_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "GitHub personal access token"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "API secret key"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"), "Google API key"),
)

SECRET_ASSIGNMENT_PATTERN = re.compile(
    r"\b(AI_KEY|API_KEY|SECRET_KEY|GCP_TOKEN|PRIVATE_KEY)"
    r"\s*=\s*(['\"])([A-Za-z0-9/+_-]{16,})\2"
)


def _basename(raw_path: str) -> str:
    """Return the normalized lowercase file name for POSIX or Windows paths."""
    normalized = raw_path.replace("\\", "/").strip()
    return PurePosixPath(normalized).name.lower()


def _is_protected_env_name(filename: str) -> bool:
    """Return True if filename refers to a secret .env file rather than a template."""
    lowered = filename.lower()
    if lowered in SAFE_ENV_TEMPLATES:
        return False
    return lowered == ".env" or lowered.startswith(".env.")


def _is_template_target(raw_path: str) -> bool:
    """Return True when the target file is an example or template file."""
    name = _basename(raw_path)
    return name in SAFE_ENV_TEMPLATES or name.endswith((".example", ".template"))


def _is_placeholder(value: str) -> bool:
    """Return True when a value looks like an obvious non-secret placeholder."""
    lowered = value.lower()
    return any(hint in lowered for hint in PLACEHOLDER_HINTS)


def _extract_written_text(args: dict[str, Any]) -> str:
    """Collect new text fragments from write/edit tool arguments."""
    chunks: list[str] = []
    for key in ("Content", "Replacement", "content", "new_string"):
        val = args.get(key)
        if isinstance(val, str):
            chunks.append(val)

    for edits_key in ("Edits", "edits"):
        edits = args.get(edits_key)
        if isinstance(edits, list):
            for item in edits:
                if isinstance(item, dict):
                    for key in ("Replacement", "new_string"):
                        val = item.get(key)
                        if isinstance(val, str):
                            chunks.append(val)
    return "\n".join(chunks)


def _check_shell_command(command: str) -> str | None:
    """Return a denial reason if a shell command is destructive or touches .env."""
    for match in ENV_CMD_PATTERN.finditer(command):
        if _is_protected_env_name(match.group(1)):
            return (
                f"Blocked shell access to '{match.group(1)}'; "
                "use '.env.example' or environment variables instead."
            )

    for pattern, reason in DESTRUCTIVE_CMD_PATTERNS:
        if pattern.search(command):
            return reason
    return None


def _check_secret_literals(text: str) -> str | None:
    """Return a denial reason if text contains a probable hardcoded secret."""
    for pattern, label in SECRET_TOKEN_PATTERNS:
        if pattern.search(text):
            return f"Blocked write containing a hardcoded {label}."

    for match in SECRET_ASSIGNMENT_PATTERN.finditer(text):
        var_name, _, secret_val = match.groups()
        if not _is_placeholder(secret_val):
            return f"Blocked write containing a hardcoded secret for {var_name}."
    return None


def evaluate_tool_call(tool_name: str, args: dict[str, Any]) -> str | None:
    """Return a denial reason if the tool call violates a guardrail, else None."""
    normalized_tool = tool_name.strip().lower()

    target_path = ""
    for key in PATH_ARG_KEYS:
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            target_path = val.strip()
            if _is_protected_env_name(_basename(target_path)):
                return (
                    f"Blocked access to '{_basename(target_path)}'; "
                    "read '.env.example' instead."
                )
            break

    if normalized_tool in SHELL_TOOLS:
        for key in COMMAND_ARG_KEYS:
            cmd = args.get(key)
            if isinstance(cmd, str) and cmd.strip():
                if reason := _check_shell_command(cmd):
                    return reason

    if normalized_tool in FILE_WRITE_TOOLS and not _is_template_target(target_path):
        written_text = _extract_written_text(args)
        if written_text:
            if reason := _check_secret_literals(written_text):
                return reason

    return None


def _parse_payload(raw: str, harness: str) -> tuple[str, dict[str, Any]] | None:
    """Extract (tool_name, args) from Antigravity or Claude Code stdin JSON."""
    if not raw.strip():
        return None
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None

    if harness == "claude":
        tool_name = str(payload.get("tool_name") or "")
        args = payload.get("tool_input")
    else:
        tool_call = payload.get("toolCall") or {}
        if not isinstance(tool_call, dict):
            return None
        tool_name = str(tool_call.get("name") or "")
        args = tool_call.get("args")

    if not tool_name or not isinstance(args, dict):
        return None
    return tool_name, args


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for PreToolUse guardrail checks."""
    parser = argparse.ArgumentParser(description="PreToolUse safety guardrail.")
    parser.add_argument(
        "--harness",
        choices=("antigravity", "claude"),
        default="antigravity",
    )
    parsed = parser.parse_args(argv)

    raw_stdin = sys.stdin.read()
    extracted = _parse_payload(raw_stdin, parsed.harness)
    reason = evaluate_tool_call(*extracted) if extracted else None

    if parsed.harness == "claude":
        if reason:
            sys.stderr.write(f"{reason}\n")
            return 2
        return 0

    result = (
        {"decision": "deny", "reason": reason}
        if reason
        else {"decision": "allow"}
    )
    sys.stdout.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
