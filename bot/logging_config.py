"""
Logging configuration for the trading bot.
Sets up file and console handlers with structured formatting.
"""

import logging
import os


def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """
    Configure logging with both file and console output.

    Args:
        log_dir: Directory to store log files.

    Returns:
        Configured root logger for the trading bot.
    """
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Prevent duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler — captures everything (DEBUG+)
    file_handler = logging.FileHandler(
        os.path.join(log_dir, "trading_bot.log"), encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler — INFO+ only
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
