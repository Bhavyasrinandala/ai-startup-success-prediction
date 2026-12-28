"""Structured console and rotating file logging."""

import logging
import sys

from utils.config import PROJECT_ROOT, get_settings

LOG_DIR = PROJECT_ROOT / "logs"


def get_logger(name: str) -> logging.Logger:
    """Return configured logger instance with console and file handlers."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    settings = get_settings()
    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(level)

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(LOG_DIR / "application.log", encoding="utf-8")
        fh.setLevel(level)
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except OSError:
        pass

    logger.propagate = False
    return logger
