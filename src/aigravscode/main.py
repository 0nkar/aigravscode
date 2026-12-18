"""Application entry point."""

from __future__ import annotations

from aigravscode.config import load_config
from aigravscode.utils import configure_logging


def main() -> int:
    """Initialize configuration and logging, then exit cleanly."""
    config = load_config()
    logger = configure_logging(debug=config.debug)
    logger.info("aigravscode initialized (debug=%s)", config.debug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
