"""Tests for deterministic Antigravity and Claude Code harness hooks."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
HOOKS_DIR = REPO_ROOT / ".agent" / "hooks"


def _load_module(name: str, filename: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HOOKS_DIR / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = _load_module("aigravscode_guard", "guard.py")
verify_on_stop = _load_module("aigravscode_verify_on_stop", "verify_on_stop.py")


class TestGuardHook(unittest.TestCase):
    """Verify PreToolUse secret, .env, and destructive command guardrails."""

    def test_denies_env_reads_posix_and_windows(self) -> None:
        for path in (".env", ".env.local", r"C:\repo\.env.production", "sub/.env"):
            reason = guard.evaluate_tool_call("read_file", {"Path": path})
            self.assertIsNotNone(reason, f"Expected denial for {path}")

    def test_allows_env_example_read(self) -> None:
        self.assertIsNone(
            guard.evaluate_tool_call("read_file", {"Path": ".env.example"})
        )
        self.assertIsNone(
            guard.evaluate_tool_call("Read", {"file_path": r"d:\app\.env.template"})
        )

    def test_denies_destructive_shell_commands(self) -> None:
        for cmd in (
            "rm -rf /",
            "git push --force origin main",
            "git push -f origin main",
            "git reset --hard HEAD~1",
        ):
            reason = guard.evaluate_tool_call("run_command", {"CommandLine": cmd})
            self.assertIsNotNone(reason, f"Expected denial for {cmd}")

    def test_allows_normal_commands(self) -> None:
        for cmd in ("pytest tests/", "ruff check .", "git status"):
            self.assertIsNone(
                guard.evaluate_tool_call("run_command", {"CommandLine": cmd})
            )

    def test_denies_hardcoded_secrets_on_write(self) -> None:
        fake_sk = "sk-" + "a" * 24
        fake_ghp = "ghp_" + "x" * 36
        self.assertIsNotNone(
            guard.evaluate_tool_call(
                "write_file",
                {"Path": "src/app.py", "Content": f'TOKEN = "{fake_sk}"\n'},
            )
        )
        self.assertIsNotNone(
            guard.evaluate_tool_call(
                "Edit",
                {"file_path": "src/app.py", "new_string": f'GH = "{fake_ghp}"'},
            )
        )

    def test_allows_placeholders_and_example_files(self) -> None:
        self.assertIsNone(
            guard.evaluate_tool_call(
                "write_file",
                {
                    "Path": "src/app.py",
                    "Content": 'API_KEY = "your_api_key_placeholder"\n',
                },
            )
        )
        self.assertIsNone(
            guard.evaluate_tool_call(
                "write_file",
                {
                    "Path": ".env.example",
                    "Content": "API_KEY=your_api_key_here\n",
                },
            )
        )

    def test_cli_contracts_for_both_harnesses(self) -> None:
        agy_payload = json.dumps(
            {"toolCall": {"name": "read_file", "args": {"Path": ".env"}}}
        )
        agy_proc = subprocess.run(
            [sys.executable, str(HOOKS_DIR / "guard.py"), "--harness", "antigravity"],
            input=agy_payload,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(agy_proc.returncode, 0)
        self.assertEqual(json.loads(agy_proc.stdout)["decision"], "deny")

        claude_payload = json.dumps(
            {"tool_name": "Read", "tool_input": {"file_path": ".env.local"}}
        )
        claude_proc = subprocess.run(
            [sys.executable, str(HOOKS_DIR / "guard.py"), "--harness", "claude"],
            input=claude_payload,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(claude_proc.returncode, 2)
        self.assertIn(".env.local", claude_proc.stderr)


class TestStopHook(unittest.TestCase):
    """Verify Stop hook loop prevention across both harnesses."""

    def test_antigravity_continuation_prevents_loop(self) -> None:
        payload = json.dumps(
            {"terminationReason": "NO_TOOL_CALL", "continuationActive": True}
        )
        proc = subprocess.run(
            [
                sys.executable,
                str(HOOKS_DIR / "verify_on_stop.py"),
                "--harness",
                "antigravity",
            ],
            input=payload,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["decision"], "stop")

    def test_claude_stop_hook_active_prevents_loop(self) -> None:
        payload = json.dumps({"stop_hook_active": True})
        proc = subprocess.run(
            [
                sys.executable,
                str(HOOKS_DIR / "verify_on_stop.py"),
                "--harness",
                "claude",
            ],
            input=payload,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
