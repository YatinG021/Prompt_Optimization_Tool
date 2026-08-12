"""Logger utility setup module.

This module provides get_logger to standardize logging output across service components.
"""

from __future__ import annotations

import logging


def get_logger(name: str) -> logging.Logger:
    """Retrieve configured Python logger instance.

    Args:
        name: Module name for logger identifier.

    Returns:
        logging.Logger: Formatted logger instance.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return logging.getLogger(name)
