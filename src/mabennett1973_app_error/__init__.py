"""
mabennett1973-app-error: A reusable application error library.

This package provides a simple, configurable error handling solution built on Python's
standard Exception and mabennett1973-app-logger.
"""

from .classes.app_error import AppError

__all__ = ["AppError"]

__author__ = "Mark Bennett"
__version__ = "1.0.0"