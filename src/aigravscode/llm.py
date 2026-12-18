"""LLM provider client interface stub."""

from __future__ import annotations

from typing import Protocol


class LLMClient(Protocol):
    """Protocol for LLM provider integrations."""

    def complete(self, prompt: str) -> str:
        """Return a completion for the given prompt."""
        ...


class BaseLLMClient:
    """Placeholder LLM client stub to be implemented per project."""

    def complete(self, prompt: str) -> str:
        """Raise NotImplementedError until a provider is wired."""
        raise NotImplementedError("Implement LLMClient.complete for your provider.")
