"""
PyTest configuration and fixtures for mabennett1973_app_error tests.
"""

import logging
import pytest
from unittest.mock import MagicMock

from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig


@pytest.fixture(autouse=True)
def reset_app_error_logger():
    """Reset AppError._logger before and after each test."""
    AppError._logger = None
    yield
    AppError._logger = None


@pytest.fixture
def mock_logger():
    """Provide a mocked logger for unit tests."""
    return MagicMock()


@pytest.fixture
def app_logger():
    """Provide a configured AppLogger instance."""
    config = LoggingConfig(level=logging.ERROR)
    return AppLogger("test_app_logger", config)


@pytest.fixture
def standard_logger():
    """Provide a standard logging.Logger instance."""
    logger = logging.getLogger("test_standard_logger")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    # Clear existing handlers to avoid interference
    logger.handlers.clear()
    return logger


@pytest.fixture
def temp_log_file(tmp_path):
    """Provide a temporary log file path."""
    return tmp_path / "test.log"


@pytest.fixture
def configured_app_logger(temp_log_file):
    """Provide an AppLogger configured to write to a temp file."""
    config = LoggingConfig(
        level=logging.DEBUG,
        file_path=str(temp_log_file),
        console_enabled=False,
        file_enabled=True
    )
    return AppLogger("configured_test_logger", config)


@pytest.fixture
def configured_standard_logger(temp_log_file):
    """Provide a standard logger configured to write to a temp file."""
    logger = logging.getLogger("configured_standard_test")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.handlers.clear()
    
    file_handler = logging.FileHandler(temp_log_file)
    file_handler.setLevel(logging.ERROR)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


@pytest.fixture
def error_with_all_params():
    """Provide an AppError with all parameters set."""
    return AppError(
        error_code=100,
        message="Test error message",
        client_message="User-friendly message",
        error_param={"key": "value"},
        error_sensitive_param={"password": "secret"},
        log_error=False,
        critical=False,
        next_action="retry",
        next_action_data={"count": 3}
    )


@pytest.fixture
def minimal_error():
    """Provide an AppError with minimal parameters."""
    return AppError(error_code=1, message="Minimal error")


@pytest.fixture
def critical_error():
    """Provide a critical AppError."""
    return AppError(
        error_code=500,
        message="Critical error",
        critical=True
    )
