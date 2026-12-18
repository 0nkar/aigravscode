"""Smoke tests for the aigravscode starter stubs."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

import aigravscode
from aigravscode.agent import Agent
from aigravscode.config import Config, load_config
from aigravscode.llm import BaseLLMClient
from aigravscode.main import main


class TestStarterStubs(unittest.TestCase):
    """Verify package imports, env config loading, and stub interfaces."""

    def test_version_defined(self) -> None:
        self.assertEqual(aigravscode.__version__, "0.0.1")

    def test_load_config_reads_environment(self) -> None:
        env = {"API_KEY": "placeholder_value", "DEBUG": "true"}
        with patch.dict(os.environ, env, clear=False):
            cfg = load_config()
        self.assertEqual(cfg.api_key, "placeholder_value")
        self.assertTrue(cfg.debug)

    def test_main_returns_zero(self) -> None:
        self.assertEqual(main(), 0)

    def test_stubs_raise_not_implemented(self) -> None:
        agent = Agent(config=Config())
        with self.assertRaises(NotImplementedError):
            agent.run("hello")
        with self.assertRaises(NotImplementedError):
            BaseLLMClient().complete("hello")


if __name__ == "__main__":
    unittest.main()
