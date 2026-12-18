"""Shared utility helpers."""

from __future__ import annotations

import logging


def configure_logging(debug: bool = False) -> logging.Logger:
    """Configure root logging level and return the package logger."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logger = logging.getLogger("aigravscode")
    logger.setLevel(level)
    return logger
