"""
Integration tests for the AppError class with real logging setups.
"""

import logging
import os
import tempfile
import pytest

from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig, HandlerFactory


class TestAppErrorWithAppLogger:
    """Test AppError integration with AppLogger."""

    def setup_method(self):
        """Reset logger before each test."""
        AppError._logger = None

    def teardown_method(self):
        """Reset logger after each test."""
        AppError._logger = None

    def test_error_logged_to_app_logger(self):
        """Test that AppError logs correctly to AppLogger."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            
            config = LoggingConfig(
                level=logging.DEBUG,
                file_path=log_file,
                console_enabled=False,
                file_enabled=True
            )
            app_logger = AppLogger("integration_test", config)
            AppError.configure(app_logger)
            
            with pytest.raises(AppError):
                raise AppError(
                    error_code=100,
                    message="Integration test error",
                    client_message="Something went wrong"
                )
            
            # Verify log file was created and contains error
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            assert "Integration test error" in log_content
            assert "100" in log_content
            assert "AppError" in log_content

    def test_multiple_errors_with_app_logger(self):
        """Test multiple errors logged to same AppLogger."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "multi.log")
            
            config = LoggingConfig(
                level=logging.DEBUG,
                file_path=log_file,
                console_enabled=False,
                file_enabled=True
            )
            app_logger = AppLogger("multi_test", config)
            AppError.configure(app_logger)
            
            errors = [
                (100, "First error"),
                (200, "Second error"),
                (300, "Third error"),
            ]
            
            for code, msg in errors:
                try:
                    raise AppError(error_code=code, message=msg)
                except AppError:
                    pass
            
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            for _, msg in errors:
                assert msg in log_content

    def test_critical_error_logged_to_app_logger(self):
        """Test critical errors are logged at critical level."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "critical.log")
            
            config = LoggingConfig(
                level=logging.DEBUG,
                file_path=log_file,
                console_enabled=False,
                file_enabled=True
            )
            app_logger = AppLogger("critical_test", config)
            AppError.configure(app_logger)
            
            try:
                raise AppError(
                    error_code=500,
                    message="Critical system failure",
                    critical=True
                )
            except AppError:
                pass
            
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            assert "Critical system failure" in log_content
            assert "500" in log_content


class TestAppErrorWithStandardLogger:
    """Test AppError integration with standard logging.Logger."""

    def setup_method(self):
        """Reset logger before each test."""
        AppError._logger = None

    def teardown_method(self):
        """Reset logger after each test."""
        AppError._logger = None

    def test_error_logged_to_file_handler(self):
        """Test AppError logs to file via standard logging."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "std.log")
            
            logger = logging.getLogger("std_test")
            logger.setLevel(logging.DEBUG)
            logger.propagate = False
            
            # Clear any existing handlers
            logger.handlers.clear()
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.ERROR)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s - '
                'errorCode=%(errorCode)s - errorClass=%(errorClass)s'
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
            AppError.configure(logger)
            
            try:
                raise AppError(
                    error_code=404,
                    message="Standard logger test",
                    client_message="Not found"
                )
            except AppError:
                pass
            
            file_handler.close()
            
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            assert "Standard logger test" in log_content
            assert "404" in log_content
            assert "AppError" in log_content

    def test_error_logged_to_stream_handler(self):
        """Test AppError logs to stream via standard logging."""
        import io
        
        logger = logging.getLogger("stream_test")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        logger.handlers.clear()
        
        stream = io.StringIO()
        stream_handler = logging.StreamHandler(stream)
        stream_handler.setLevel(logging.ERROR)
        
        # Add formatter to include extra fields
        formatter = logging.Formatter('%(message)s - %(levelname)s - %(errorCode)s')
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        
        AppError.configure(logger)
        
        try:
            raise AppError(
                error_code=503,
                message="Stream handler test"
            )
        except AppError:
            pass
        
        log_output = stream.getvalue()
        assert "Stream handler test" in log_output
        assert "ERROR" in log_output


class TestAppErrorWithExtraParameters:
    """Test AppError with various extra parameters."""

    def setup_method(self):
        """Reset logger before each test."""
        AppError._logger = None

    def teardown_method(self):
        """Reset logger after each test."""
        AppError._logger = None

    def test_error_with_error_param_logged_correctly(self):
        """Test that error_param is logged correctly."""
        mock_handler = logging.Handler()
        logged_records = []
        
        class TestHandler(logging.Handler):
            def emit(self, record):
                logged_records.append(record)
        
        mock_handler = TestHandler()
        mock_handler.setLevel(logging.ERROR)
        
        logger = logging.getLogger("extra_param_test")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        logger.handlers.clear()
        logger.addHandler(mock_handler)
        
        AppError.configure(logger)
        
        error_params = {
            "user_id": 12345,
            "action": "delete",
            "resource": "database"
        }
        
        try:
            raise AppError(
                error_code=403,
                message="Permission denied",
                error_param=error_params
            )
        except AppError:
            pass
        
        assert len(logged_records) == 1
        record = logged_records[0]
        assert record.__dict__['errorParam'] == error_params

    def test_error_with_next_action_logged_correctly(self):
        """Test that next_action is available in exception."""
        mock_handler = logging.Handler()
        logged_records = []
        
        class TestHandler(logging.Handler):
            def emit(self, record):
                logged_records.append(record)
        
        mock_handler = TestHandler()
        mock_handler.setLevel(logging.ERROR)
        
        logger = logging.getLogger("next_action_test")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        logger.handlers.clear()
        logger.addHandler(mock_handler)
        
        AppError.configure(logger)
        
        try:
            raise AppError(
                error_code=429,
                message="Rate limit exceeded",
                next_action="retry",
                next_action_data={"after_seconds": 60}
            )
        except AppError as e:
            assert e.next_action == "retry"
            assert e.next_action_data == {"after_seconds": 60}


class TestAppErrorInheritance:
    """Test AppError inheritance and custom error classes."""

    def setup_method(self):
        """Reset logger before each test."""
        AppError._logger = None

    def teardown_method(self):
        """Reset logger after each test."""
        AppError._logger = None

    def test_custom_error_inherits_all_functionality(self):
        """Test that custom error classes inherit all AppError functionality."""
        class DatabaseError(AppError):
            pass
        
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "custom.log")
            
            config = LoggingConfig(
                level=logging.DEBUG,
                file_path=log_file,
                console_enabled=False,
                file_enabled=True
            )
            app_logger = AppLogger("custom_test", config)
            DatabaseError.configure(app_logger)
            
            try:
                raise DatabaseError(
                    error_code=1001,
                    message="Connection failed",
                    client_message="Unable to connect to database"
                )
            except DatabaseError as e:
                assert e.error_class == "DatabaseError"
                assert str(e) == "[DatabaseError](1001): Connection failed"
            
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            assert "Connection failed" in log_content
            assert "DatabaseError" in log_content

    def test_error_hierarchy_with_multiple_levels(self):
        """Test multiple levels of error inheritance."""
        class ApplicationError(AppError):
            pass
        
        class DatabaseError(ApplicationError):
            pass
        
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "hierarchy.log")
            
            config = LoggingConfig(
                level=logging.DEBUG,
                file_path=log_file,
                console_enabled=False,
                file_enabled=True
            )
            app_logger = AppLogger("hierarchy_test", config)
            DatabaseError.configure(app_logger)
            
            try:
                raise DatabaseError(
                    error_code=2001,
                    message="Query failed"
                )
            except DatabaseError as e:
                assert e.error_class == "DatabaseError"
                assert isinstance(e, ApplicationError)
                assert isinstance(e, AppError)
            
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            assert "Query failed" in log_content
