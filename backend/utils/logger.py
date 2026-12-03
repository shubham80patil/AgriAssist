"""Logging configuration utility for AgriAssist backend.

Provides structured, timestamped log formatters with consistent formatting across
all services, routers, and pipeline stages.
"""

import logging
import sys
from typing import Optional


LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def configure_root_logger(level: int = logging.INFO) -> None:
    """Configure the root logger with the standard format and handlers.

    Args:
        level: Minimum logging level (default: logging.INFO).
    """
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
        root_logger.setLevel(level)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Obtain a logger instance with configured standard formatting.

    Args:
        name: Name of the logger, typically __name__.

    Returns:
        logging.Logger: Configured logger instance.
    """
    configure_root_logger()
    logger = logging.getLogger(name or "agriassist")
    return logger
