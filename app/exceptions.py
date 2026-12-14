from __future__ import annotations


class AppError(Exception):
    """Base application error raised by service/domain logic."""

    status_code: int = 500

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    status_code = 400


class NotFoundError(AppError):
    status_code = 404


class PayloadTooLargeError(AppError):
    status_code = 413


class UnprocessableResumeError(AppError):
    status_code = 422
