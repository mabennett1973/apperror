"""
mab73-apperror: A reusable application error library.

This package provides a simple, configurable error handling solution built on Python's
standard Exception and mab73-applogger.
"""

from .classes.app_error import AppError

__all__ = ["AppError"]

__author__ = "Mark Bennett"
__version__ = "1.0.0"