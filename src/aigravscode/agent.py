"""Core agent interface stub."""

from __future__ import annotations

from aigravscode.config import Config
from aigravscode.llm import LLMClient


class Agent:
    """Minimal agent scaffold wrapping configuration and an LLM client."""

    def __init__(self, config: Config, llm: LLMClient | None = None) -> None:
        self.config = config
        self.llm = llm

    def run(self, task: str) -> str:
        """Execute a task; raise NotImplementedError in starter stub."""
        raise NotImplementedError("Implement Agent.run for your workflow.")
