"""
file: test_logging.py
description: Unit tests for the global logging configuration.
"""

import pytest
import logging
from pathlib import Path
import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from logging_config import get_logger, set_log_level, setup_logging


def test_get_logger_returns_logger():
    """
    Test that get_logger returns a valid logger instance.
    
    Returns:
        None
    """
    logger = get_logger("test_module")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_module"


def test_logger_with_name():
    """
    Test logger naming with __name__.
    
    Returns:
        None
    """
    logger = get_logger(__name__)
    assert logger.name == __name__


def test_set_log_level():
    """
    Test changing log level at runtime.
    
    Returns:
        None
    """
    # Get root logger
    root_logger = logging.getLogger()
    
    # Set to DEBUG
    set_log_level(logging.DEBUG)
    assert root_logger.level == logging.DEBUG
    
    # Set to WARNING
    set_log_level(logging.WARNING)
    assert root_logger.level == logging.WARNING
    
    # Reset to INFO
    set_log_level(logging.INFO)


def test_logger_custom_level():
    """
    Test logger with custom level override.
    
    Returns:
        None
    """
    logger = get_logger("custom_test", level=logging.DEBUG)
    assert logger.level == logging.DEBUG


def test_log_messages(capsys):
    """
    Test that log messages are output correctly.
    
    Args:
        capsys: Pytest fixture to capture stdout/stderr.
    
    Returns:
        None
    """
    logger = get_logger("test_output")
    
    # Log a test message
    test_message = "Test log message"
    logger.info(test_message)
    
    # Capture output
    captured = capsys.readouterr()
    
    # Verify message appears in output
    assert test_message in captured.out or test_message in captured.err


def test_logging_with_exception():
    """
    Test logging exceptions with traceback.
    
    Returns:
        None
    """
    logger = get_logger("test_exception")
    
    try:
        # Intentionally raise an exception
        raise ValueError("Test exception")
    except ValueError:
        # This should not raise an error
        logger.error("Caught exception", exc_info=True)


def test_logs_directory_exists():
    """
    Test that logs directory is created.
    
    Returns:
        None
    """
    # Reason: setup_logging() should create the logs directory automatically
    logs_dir = Path(__file__).parent.parent / "logs"
    assert logs_dir.exists()
    assert logs_dir.is_dir()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
