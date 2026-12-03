# mabennett1973-app-error

A powerful, reusable application error handling library for Python that provides structured error management with automatic logging integration across packages and modules.

## Description

`mabennett1973-app-error` is a lightweight error handling utility that wraps Python's built-in `Exception` class to provide structured error reporting with integrated logging. It's designed to work seamlessly with [`mabennett1973-app-logger`](https://github.com/mabennett1973/mabennett1973-app-logger) (or any standard `logging.Logger`) to provide centralized error control at the application level.

This library is particularly powerful when used across an application with multiple packages and modules, allowing you to:
- Catch and log different error types across separate packages
- Control logging behavior from the main application level
- Maintain consistent error formatting and structure
- Create custom error classes with automatic inheritance
- Separate sensitive data from logged information

## Features

- **Structured Error Objects**: Rich error objects with error codes, messages, and metadata
- **Automatic Logging**: Errors can auto-log when configured with a logger
- **Centralized Control**: Configure logging once at the app level, control all errors across modules
- **Custom Error Classes**: Create domain-specific error classes that inherit all functionality
- **Separation of Concerns**: Keep sensitive data separate from what gets logged
- **Flexible Logger Support**: Works with both `AppLogger` and standard `logging.Logger`
- **No Breaking Changes**: Inherits from `Exception`, so all standard exception handling works
- **Next Action Support**: Include guidance on what to do when an error occurs

## Installation

### From PyPI

```bash
pip install mabennett1973-app-error
```

### From Source

```bash
git clone https://github.com/mabennett1973/mabennett1973-app-error
cd mabennett1973-app-error
pip install -e .
```

### Development Installation

```bash
pip install -e ".[dev]"
```

## Quick Start

### Basic Usage

```python
from mabennett1973_app_error import AppError

# Create and raise an error
raise AppError(
    error_code=1001,
    message="Database connection failed",
    client_message="Unable to connect to the database. Please try again later."
)
```

### With Logger Configuration

```python
import logging
from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig

# Setup once in your main application
logger = AppLogger("my_application")
AppError.configure(logger)

# Now anywhere in your code, errors will be logged automatically
raise AppError(
    error_code=2001,
    message="Authentication failed",
    client_message="Invalid credentials. Please check your username and password."
)
```

### Import Options

```python
# Most common - just get AppError
from mabennett1973_app_error import AppError

# Direct access (same as above)
from mabennett1973_app_error.classes.app_error import AppError
```

## Usage Examples

### Basic Error Handling

```python
from mabennett1973_app_error import AppError

try:
    # Some operation that might fail
    raise AppError(
        error_code=404,
        message="Resource not found",
        client_message="The item you're looking for doesn't exist."
    )
except AppError as e:
    print(f"Error {e.error_code}: {e.message}")
    print(f"User message: {e.client_message}")
```

### Error with Context Parameters

```python
from mabennett1973_app_error import AppError

try:
    # Operation with specific context
    raise AppError(
        error_code=500,
        message="Payment processing failed",
        client_message="Your payment could not be processed. Please try again.",
        error_param={
            "payment_id": "pay_12345",
            "amount": 99.99,
            "currency": "USD",
            "gateway": "stripe"
        }
    )
except AppError as e:
    # Access all error details
    print(f"Error Code: {e.error_code}")
    print(f"Message: {e.message}")
    print(f"Context: {e.error_param}")
    print(f"String: {str(e)}")  # [AppError](500): Payment processing failed
```

### Critical Errors

```python
from mabennett1973_app_error import AppError

# Mark an error as critical (logged at CRITICAL level)
raise AppError(
    error_code=9000,
    message="System shutdown initiated",
    critical=True,
    client_message="The system is performing an emergency shutdown."
)
```

### Errors with Next Action Guidance

```python
from mabennett1973_app_error import AppError

try:
    raise AppError(
        error_code=429,
        message="Rate limit exceeded",
        client_message="Too many requests. Please wait before trying again.",
        next_action="retry",
        next_action_data={"after_seconds": 60}
    )
except AppError as e:
    if e.next_action == "retry":
        wait_time = e.next_action_data["after_seconds"]
        print(f"Please wait {wait_time} seconds before retrying")
```

### Sensitive Data Separation

```python
from mabennett1973_app_error import AppError

try:
    raise AppError(
        error_code=401,
        message="Authentication failed",
        client_message="Invalid credentials. Please try again.",
        error_param={
            "username": "user@example.com",
            "attempted_method": "password"
        },
        error_sensitive_param={
            "password_hash": "abc123...",  # This won't be logged
            "jwt_token": "eyJhbGci..."     # This won't be logged
        }
    )
except AppError as e:
    # error_param is logged, error_sensitive_param is not
    # Use error_sensitive_param for passwords, tokens, etc.
    pass
```

### Disabling Automatic Logging

```python
from mabennett1973_app_error import AppError

# Some errors shouldn't be logged (e.g., expected validation errors)
raise AppError(
    error_code=400,
    message="Invalid input",
    client_message="Please check your input",
    log_error=False  # Don't log this error
)
```

### Custom Error Classes

Create domain-specific error classes that automatically inherit all functionality:

```python
from mabennett1973_app_error import AppError

# Database errors
class DatabaseError(AppError):
    pass

# Authentication errors  
class AuthenticationError(AppError):
    pass

# Validation errors
class ValidationError(AppError):
    pass

# Usage
try:
    raise DatabaseError(
        error_code=1001,
        message="Connection pool exhausted",
        client_message="Database is temporarily unavailable."
    )
except DatabaseError as e:
    print(f"Database error: {e.error_class} - {e.error_code}")
    # Output: Database error: DatabaseError - 1001
```

### Error Class Hierarchy

Create hierarchical error classes for better organization:

```python
from mabennett1973_app_error import AppError

# Base application error
class ApplicationError(AppError):
    pass

# Specific error types
class DatabaseError(ApplicationError):
    pass

class QueryError(DatabaseError):
    pass

class ConnectionError(DatabaseError):
    pass

# Usage
try:
    raise QueryError(
        error_code=2001,
        message="SQL syntax error",
        client_message="There was a problem with your query."
    )
except QueryError as e:
    # Can catch as QueryError, DatabaseError, or ApplicationError
    print(f"Error: {e}")
    print(f"Is DatabaseError: {isinstance(e, DatabaseError)}")
    print(f"Is ApplicationError: {isinstance(e, ApplicationError)}")
```

### Multiple Loggers for Different Error Types

Configure different loggers for different error categories:

```python
from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig

# Setup base logger
base_logger = AppLogger("my_app")
AppError.configure(base_logger)

# Configure custom error classes with separate loggers
security_logger = AppLogger("security", LoggingConfig(level="WARNING"))
AuthenticationError = type('AuthenticationError', (AppError,), {})
AuthenticationError.configure(security_logger)

# Now authentication errors go to security logger, others to base logger
```

### Integration with AppLogger

```python
from mabennett1973_app_error import AppError
from mabennett1973_app_logger import AppLogger, LoggingConfig
import logging

# Configure with AppLogger
config = LoggingConfig(
    level=logging.DEBUG,
    console_enabled=True,
    file_enabled=True,
    file_path="logs/app.log"
)
logger = AppLogger("my_app", config)
AppError.configure(logger)

# Errors are now logged to both console and file with full context
raise AppError(
    error_code=500,
    message="Internal server error",
    client_message="Something went wrong on our end.",
    error_param={"request_id": "req_123"}
)
```

### Integration with Standard Logger

```python
import logging
from mabennett1973_app_error import AppError

# Configure with standard logging.Logger
logger = logging.getLogger("my_app")
logger.setLevel(logging.ERROR)
handler = logging.FileHandler("errors.log")
logger.addHandler(handler)

AppError.configure(logger)

# Works the same way
raise AppError(
    error_code=500,
    message="Server error"
)
```

## Configuration

### AppError.configure()

Configure the logger that AppError uses for automatic logging:

```python
AppError.configure(logger)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `logger` | `logging.Logger` or `AppLogger` | The logger instance to use for error logging |

**Note:** This is a class method, so it affects all instances of AppError and its subclasses.

### AppError Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `error_code` | `int` | **required** | Numeric error code for identification |
| `message` | `str` | **required** | Technical error message (for developers) |
| `client_message` | `str \| None` | `None` | User-friendly message (for end users) |
| `error_param` | `dict \| None` | `None` | Additional context (logged, not sensitive) |
| `error_sensitive_param` | `dict \| None` | `None` | Sensitive data (never logged) |
| `log_error` | `bool` | `True` | Whether to automatically log the error |
| `critical` | `bool` | `False` | Log at CRITICAL level instead of ERROR |
| `next_action` | `str \| None` | `None` | Suggested action to resolve the error |
| `next_action_data` | `dict \| None` | `None` | Data related to the next action |

## Error Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `error_code` | `int` | The error code |
| `message` | `str` | The error message |
| `client_message` | `str \| None` | User-friendly message |
| `error_param` | `dict \| None` | Context parameters (logged) |
| `error_sensitive_param` | `dict \| None` | Sensitive parameters (not logged) |
| `error_scratchpad` | `dict` | Temporary storage for error handling |
| `error_class` | `str` | Name of the error class |
| `next_action` | `str \| None` | Suggested next action |
| `next_action_data` | `dict \| None` | Data for the next action |

## Logging Context

When an error is logged, the following context is automatically added to the log record:

- `errorCode`: The error code
- `errorClass`: The error class name
- `clientMessage`: The client-friendly message
- `errorParam`: The error parameters

Your custom logger can access these via the log record's `__dict__` or using the `extra` parameter.

## Project Structure

```
mabennett1973_app_error/
├── src/
│   └── mabennett1973_app_error/
│       ├── __init__.py          # Public API
│       └── classes/
│           └── app_error.py     # AppError class
├── tests/
│   ├── unit/                    # Unit tests
│   │   ├── __init__.py
│   │   └── test_app_error.py    # AppError unit tests
│   ├── integration/             # Integration tests
│   │   ├── __init__.py
│   │   └── test_app_error_integration.py  # Integration tests
│   ├── conftest.py              # pytest fixtures
│   └── __init__.py
├── .github/                     # GitHub configuration
├── LICENSES/                    # License files
├── Makefile                     # Build commands
├── pyproject.toml               # Project configuration
├── uv.lock                      # Dependency lock file
└── README.md                    # This file
```

## Development

### Prerequisites

- Python 3.10+
- [uv](https://github.com/astral-sh/uv)

### Setting Up Development Environment

```bash
# Create virtual environment and install dependencies
uv sync --extra dev

# Or create a virtual environment first
uv venv .venv
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows

# Then install dependencies
uv sync --extra dev
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage report
uv run pytest --cov=mabennett1973_app_error

# Run with coverage and missing lines
uv run pytest --cov=mabennett1973_app_error --cov-report=term-missing

# Run specific test file
uv run pytest tests/unit/test_app_error.py

# Run specific test
uv run pytest tests/unit/test_app_error.py::TestAppErrorInitialization::test_minimal_initialization
```

### Code Quality

This project uses:
- **pytest** for testing
- **pytest-mock** for mocking

### Test Structure

The test suite is organized as follows:

```
tests/
├── unit/                    # Unit tests
│   ├── __init__.py
│   └── test_app_error.py    # AppError class tests
└── integration/             # Integration tests
    ├── __init__.py
    └── test_app_error_integration.py  # Full logger functionality tests
```

### Test Coverage

The test suite provides comprehensive coverage:
- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test complete error handling workflows with real loggers
- **Coverage**: Run coverage reports to ensure quality

Run coverage report:

```bash
uv run pytest --cov=mabennett1973_app_error --cov-report=html
```

Then open `htmlcov/index.html` in your browser.

### Lock File

This project uses `uv.lock` for reproducible builds. The lock file pins all dependencies (including transitive dependencies) to ensure consistent installations across environments.

To update dependencies:

```bash
# Add a new dependency
uv add pytest

# Add a dev dependency
uv add --dev mypy

# Update all dependencies
uv sync --upgrade
```

## Best Practices

### 1. Configure Once, Use Everywhere

Setup your logger configuration in your main application entry point:

```python
# main.py
from mabennett1973_app_logger import AppLogger, LoggingConfig
from mabennett1973_app_error import AppError

logger = AppLogger("my_app")
AppError.configure(logger)

# Then import and use AppError throughout your application
```

### 2. Create Domain-Specific Error Classes

```python
# errors.py
from mabennett1973_app_error import AppError

class DatabaseError(AppError):
    pass

class PaymentError(AppError):
    pass

class ValidationError(AppError):
    pass
```

### 3. Use Error Codes for Programmatic Handling

```python
try:
    process_payment()
except PaymentError as e:
    if e.error_code == 1001:
        handle_insufficient_funds()
    elif e.error_code == 1002:
        handle_invalid_card()
    else:
        handle_generic_payment_error()
```

### 4. Separate Sensitive Data

```python
# Good: Sensitive data kept separate
raise AppError(
    error_code=401,
    message="Authentication failed",
    error_param={"username": "user@example.com"},  # Logged
    error_sensitive_param={"password": "secret"}    # Not logged
)
```

### 5. Provide Actionable Next Steps

```python
raise AppError(
    error_code=429,
    message="Rate limit exceeded",
    next_action="retry",
    next_action_data={"after_seconds": 60}
)
```

### 6. Use Client Messages for End Users

```python
# Technical message for logs
# Client message for UI
raise AppError(
    error_code=500,
    message="Database connection pool exhausted",  # Devs
    client_message="Service temporarily unavailable. Please try again later."  # Users
)
```

## Contributing

Contributions are welcome! Please read our [Contributing Guide](.github/CONTRIBUTING.md) before submitting a pull request.

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests: `pytest`
5. Run linting: `ruff check .`
6. Commit your changes
7. Push to your fork
8. Submit a Pull Request

## License

This project is licensed under the GNU Lesser General Public License v3.0 or later (LGPL-3.0-or-later). See the [LICENSES](Licenses) folder for details.

## Related Packages

- **[mabennett1973-app-logger](https://github.com/mabennett1973/mabennett1973-app-logger)**: The companion logging library that works seamlessly with this error handler

## Acknowledgments

This project is built on Python's excellent [logging module](https://docs.python.org/3/library/logging.html) and [Exception](https://docs.python.org/3/library/exceptions.html#Exception) class.

---

**Author**: Mark Bennett  
**Repository**: [GitHub](https://github.com/mabennett1973/mabennett1973-app-error)  
**Issues**: [Report Issues](https://github.com/mabennett1973/mabennett1973-app-error/issues)
