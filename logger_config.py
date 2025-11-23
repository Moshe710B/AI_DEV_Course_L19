"""
Centralized logging configuration for all agents
"""
import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(agent_name: str, log_dir: str = "./logs") -> logging.Logger:
    """
    Set up a logger for a specific agent

    Args:
        agent_name: Name of the agent (e.g., 'EmailExtraction')
        log_dir: Directory to store log files

    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    # Create logger
    logger = logging.getLogger(agent_name)
    logger.setLevel(logging.DEBUG)

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    # File handler
    log_filename = f"{agent_name.lower().replace(' ', '_')}.log"
    log_path = os.path.join(log_dir, log_filename)
    file_handler = logging.FileHandler(log_path, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        '[%(asctime)s] [%(name)s] [%(levelname)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def log_success(logger: logging.Logger, message: str):
    """Log a success message"""
    logger.info(f"SUCCESS - {message}")


def log_error(logger: logging.Logger, message: str, exc_info=None):
    """Log an error message"""
    logger.error(message, exc_info=exc_info)
