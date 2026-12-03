"""
Unit tests for the AppError class.
"""

import logging
import pytest
from unittest.mock import MagicMock, patch

from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig


class TestAppErrorInitialization:
    """Test AppError initialization with various parameters."""

    def test_minimal_initialization(self):
        """Test AppError with minimal required parameters."""
        error = AppError(error_code=100, message="Test error message")
        
        assert error.error_code == 100
        assert error.message == "Test error message"
        assert error.client_message is None
        assert error.error_param is None
        assert error.error_sensitive_param is None
        assert error.error_scratchpad == {}
        assert error.error_class == "AppError"
        assert error.next_action is None
        assert error.next_action_data is None
        assert error.args == ("Test error message",)

    def test_full_initialization(self):
        """Test AppError with all parameters."""
        error = AppError(
            error_code=200,
            message="Full error message",
            client_message="User-friendly message",
            error_param={"key": "value"},
            error_sensitive_param={"password": "secret"},
            log_error=False,
            critical=True,
            next_action="retry",
            next_action_data={"count": 3}
        )
        
        assert error.error_code == 200
        assert error.message == "Full error message"
        assert error.client_message == "User-friendly message"
        assert error.error_param == {"key": "value"}
        assert error.error_sensitive_param == {"password": "secret"}
        assert error.error_class == "AppError"
        assert error.next_action == "retry"
        assert error.next_action_data == {"count": 3}

    def test_error_scratchpad_is_empty_dict(self):
        """Test that error_scratchpad is initialized as empty dict."""
        error = AppError(error_code=100, message="Test")
        assert isinstance(error.error_scratchpad, dict)
        assert len(error.error_scratchpad) == 0

    def test_error_is_subclass_of_exception(self):
        """Test that AppError inherits from Exception."""
        assert issubclass(AppError, Exception)

    def test_can_be_raised_and_caught(self):
        """Test that AppError can be raised and caught like a normal exception."""
        with pytest.raises(AppError) as exc_info:
            raise AppError(error_code=500, message="Raised error")
        
        assert exc_info.value.error_code == 500
        assert exc_info.value.message == "Raised error"


class TestAppErrorStringRepresentation:
    """Test AppError string representation."""

    def test_str_format(self):
        """Test the __str__ method format."""
        error = AppError(error_code=404, message="Not found")
        expected = "[AppError](404): Not found"
        assert str(error) == expected

    def test_str_with_custom_error_class(self):
        """Test string representation with custom error class."""
        class CustomError(AppError):
            pass
        
        error = CustomError(error_code=500, message="Internal error")
        assert str(error) == "[CustomError](500): Internal error"


class TestAppErrorConfigure:
    """Test AppError.configure() class method."""

    def test_configure_with_logging_logger(self):
        """Test configuring with standard logging.Logger."""
        logger = logging.getLogger("test_logger")
        
        AppError.configure(logger)
        
        assert AppError._logger is logger

    def test_configure_with_app_logger(self):
        """Test configuring with AppLogger."""
        config = LoggingConfig(level="ERROR")
        logger = AppLogger("test_app_logger", config)
        
        AppError.configure(logger)
        
        assert AppError._logger is logger

    def test_configure_with_invalid_logger_raises_type_error(self):
        """Test that invalid logger type raises TypeError."""
        with pytest.raises(TypeError) as exc_info:
            AppError.configure("not a logger")
        
        assert "Logger must be a logging.Logger or AppLogger" in str(exc_info.value)

    def test_configure_with_none_raises_type_error(self):
        """Test that None as logger raises TypeError."""
        with pytest.raises(TypeError) as exc_info:
            AppError.configure(None)
        
        assert "Logger must be a logging.Logger or AppLogger" in str(exc_info.value)

    def test_configure_can_be_called_multiple_times(self):
        """Test that configure can be called multiple times to change logger."""
        logger1 = logging.getLogger("logger1")
        logger2 = logging.getLogger("logger2")
        
        AppError.configure(logger1)
        assert AppError._logger is logger1
        
        AppError.configure(logger2)
        assert AppError._logger is logger2


class TestAppErrorLogging:
    """Test AppError logging functionality."""

    def setup_method(self):
        """Reset logger before each test."""
        AppError._logger = None

    def teardown_method(self):
        """Reset logger after each test."""
        AppError._logger = None

    def test_error_not_logged_when_logger_not_configured(self):
        """Test that error is not logged when no logger is configured."""
        with patch.object(logging.Logger, 'error', wraps=logging.Logger.error) as mock_error:
            error = AppError(error_code=100, message="Test error", log_error=True)
            
            # No logging should occur
            mock_error.assert_not_called()

    def test_error_logged_when_logger_configured(self):
        """Test that error is logged when logger is configured."""
        mock_logger = MagicMock(spec=logging.Logger)
        AppError.configure(mock_logger)
        
        with pytest.raises(AppError):
            raise AppError(error_code=100, message="Test error", log_error=True)
        
        mock_logger.error.assert_called_once()

    def test_error_logged_with_correct_extra_parameters(self):
        """Test that logging includes correct extra parameters."""
        mock_logger = MagicMock(spec=logging.Logger)
        AppError.configure(mock_logger)
        
        try:
            raise AppError(
                error_code=404,
                message="Resource not found",
                client_message="The requested item doesn't exist",
                error_param={"resource_id": 123}
            )
        except AppError:
            pass
        
        call_args = mock_logger.error.call_args
        assert call_args[0][0] == "Resource not found"
        assert call_args[1]['extra']['errorCode'] == 404
        assert call_args[1]['extra']['errorClass'] == "AppError"
        assert call_args[1]['extra']['clientMessage'] == "The requested item doesn't exist"
        assert call_args[1]['extra']['errorParam'] == {"resource_id": 123}

    def test_critical_flag_calls_critical_instead_of_error(self):
        """Test that critical=True calls critical instead of error."""
        mock_logger = MagicMock(spec=logging.Logger)
        AppError.configure(mock_logger)
        
        try:
            raise AppError(
                error_code=500,
                message="Critical failure",
                critical=True
            )
        except AppError:
            pass
        
        mock_logger.critical.assert_called_once()
        mock_logger.error.assert_not_called()

    def test_log_error_false_does_not_log(self):
        """Test that log_error=False prevents logging."""
        mock_logger = MagicMock(spec=logging.Logger)
        AppError.configure(mock_logger)
        
        try:
            raise AppError(
                error_code=100,
                message="Test error",
                log_error=False
            )
        except AppError:
            pass
        
        mock_logger.error.assert_not_called()
        mock_logger.critical.assert_not_called()

    def test_logging_with_app_logger(self):
        """Test logging works correctly with AppLogger."""
        config = LoggingConfig(level=logging.ERROR)
        app_logger = AppLogger("test_logger", config)
        AppError.configure(app_logger)
        
        # Should not raise
        error = AppError(error_code=100, message="Test with AppLogger")
        assert error.message == "Test with AppLogger"


class TestCustomErrorClasses:
    """Test creating custom error classes that inherit from AppError."""

    def test_custom_error_class_preserves_name(self):
        """Test that custom error classes preserve their class name."""
        class DatabaseError(AppError):
            pass
        
        error = DatabaseError(error_code=1001, message="Database connection failed")
        assert error.error_class == "DatabaseError"
        assert str(error) == "[DatabaseError](1001): Database connection failed"

    def test_custom_error_class_inherits_configure(self):
        """Test that custom error classes share the configured logger."""
        mock_logger = MagicMock(spec=logging.Logger)
        AppError.configure(mock_logger)
        
        class ValidationError(AppError):
            pass
        
        try:
            raise ValidationError(error_code=400, message="Invalid input")
        except ValidationError:
            pass
        
        mock_logger.error.assert_called_once()

    def test_custom_error_class_can_have_separate_logger(self):
        """Test that custom error classes can have separate loggers."""
        base_logger = MagicMock(spec=logging.Logger)
        custom_logger = MagicMock(spec=logging.Logger)
        
        AppError.configure(base_logger)
        ValidationError = type('ValidationError', (AppError,), {})
        ValidationError.configure(custom_logger)
        
        try:
            raise AppError(error_code=100, message="Base error")
        except AppError:
            pass
        
        try:
            raise ValidationError(error_code=200, message="Custom error")
        except ValidationError:
            pass
        
        base_logger.error.assert_called_once()
        custom_logger.error.assert_called_once()
