"""Environment-backed configuration loader."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """Runtime application settings loaded from environment variables."""

    api_key: str | None = None
    debug: bool = False


def load_config() -> Config:
    """Load configuration from `.env` (when python-dotenv is installed) and env."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        pass
    else:
        load_dotenv()

    raw_debug = os.getenv("DEBUG", "false").strip().lower()
    return Config(
        api_key=os.getenv("API_KEY") or None,
        debug=raw_debug in {"1", "true", "yes", "on"},
    )
