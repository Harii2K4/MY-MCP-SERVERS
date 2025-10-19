"""
file: logging_config.py
description: Global logging configuration for Crawl4AI MCP server.
            Import and use get_logger() throughout the project for consistent logging.

Usage:
    from logging_config import get_logger
    
    logger = get_logger(__name__)
    logger.info("This is an info message")
    logger.error("This is an error message")
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional


# Global logging configuration
LOG_LEVEL = logging.DEBUG  # Allow all levels for file logging
CONSOLE_LOG_LEVEL = logging.INFO  # Only INFO, WARNING, ERROR for console
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Log file configuration
LOG_DIR = Path(__file__).parent / "logs"
LOG_FILE = LOG_DIR / "crawl4ai_mcp.log"
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
BACKUP_COUNT = 5


def setup_logging(
    level: int = LOG_LEVEL,
    console_level: int = CONSOLE_LOG_LEVEL,
    log_to_file: bool = True,
    log_to_console: bool = True,
    log_file: Optional[Path] = None
) -> None:
    """
    Configure the root logger with file and console handlers.
    
    This function should be called once at application startup to configure
    global logging settings. Individual loggers can be obtained using get_logger().
    
    Args:
        level (int): Logging level for file logging (e.g., logging.DEBUG, logging.INFO).
        console_level (int): Logging level for console output (default: INFO).
        log_to_file (bool): Whether to log to a file.
        log_to_console (bool): Whether to log to console.
        log_file (Optional[Path]): Custom log file path. Defaults to LOG_FILE.
    
    Returns:
        None
    """
    # Create logs directory if it doesn't exist
    if log_to_file:
        log_dir = log_file.parent if log_file else LOG_DIR
        log_dir.mkdir(parents=True, exist_ok=True)
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(min(level, console_level))  # Use lowest level
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
    
    # Add console handler (only INFO and above)
    # CRITICAL: Use sys.stderr for MCP servers - stdout is reserved for JSON-RPC messages only
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(console_level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    
    # Add file handler (all levels)
    if log_to_file:
        file_path = log_file if log_file else LOG_FILE
        file_handler = RotatingFileHandler(
            file_path,
            maxBytes=MAX_LOG_SIZE,
            backupCount=BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)


def get_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    """
    Get a logger instance for a specific module.
    
    Args:
        name (str): Name of the logger (typically __name__ of the module).
        level (Optional[int]): Optional logging level override for this logger.
    
    Returns:
        logging.Logger: Configured logger instance.
    
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Processing started")
        >>> logger.error("An error occurred", exc_info=True)
    """
    logger = logging.getLogger(name)
    
    if level is not None:
        logger.setLevel(level)
    
    return logger


def set_log_level(level: int, console_level: int = None) -> None:
    """
    Change the global logging level at runtime.
    
    Args:
        level (int): New logging level for file logging.
        console_level (Optional[int]): New logging level for console output. 
                                       If None, uses the file level.
    
    Returns:
        None
    """
    root_logger = logging.getLogger()
    
    if console_level is None:
        console_level = level
    
    # Set root logger to the lowest level
    root_logger.setLevel(min(level, console_level))
    
    # Update handlers based on type
    for handler in root_logger.handlers:
        if isinstance(handler, logging.StreamHandler):
            handler.setLevel(console_level)
        elif isinstance(handler, RotatingFileHandler):
            handler.setLevel(level)


# Initialize logging on module import
# Reason: Ensures logging is configured when this module is imported anywhere
setup_logging()
