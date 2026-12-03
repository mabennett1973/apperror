import logging
from mabennett1973_app_logger import AppLogger

class AppError(Exception):

    _logger: logging.Logger | AppLogger | None = None

    @classmethod
    def configure(cls, logger: logging.Logger | AppLogger):
        if not isinstance(logger, (logging.Logger, AppLogger)):
            raise TypeError("Logger must be a logging.Logger or AppLogger")
        cls._logger = logger

    def __init__(
        self,
        error_code: int,
        message: str,
        client_message: str | None = None,
        error_param: dict | None = None,
        error_sensitive_param: dict | None = None,
        log_error: bool = True,
        critical: bool = False,
        next_action: str | None = None,
        next_action_data: dict | None = None
    ):
        self.error_code = error_code
        self.message = message
        self.client_message = client_message
        self.error_param = error_param
        self.error_sensitive_param = error_sensitive_param
        self.error_scratchpad = {}
        self.error_class = type(self).__name__
        self.next_action = next_action
        self.next_action_data = next_action_data

        super().__init__(message)

        if log_error and self._logger is not None:

            logger_call = self._logger.critical if critical else self._logger.error

            logger_call(
                self.message,
                extra={
                    "errorCode": self.error_code,
                    "errorClass": self.error_class,
                    "clientMessage": self.client_message,
                    "errorParam": self.error_param,
                }
            )

    def __str__(self):
        return f"[{self.error_class}]({self.error_code}): {self.message}"

"""
# Usage with AppLogger

# Do this once in the application, at the main.py level to setup
from my_app_logger import AppLogger
from my_app_exception import AppException

logger = AppLogger("my_application")

AppException.configure(logger)

"""