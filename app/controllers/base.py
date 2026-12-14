from __future__ import annotations

from fastapi import HTTPException

from app.exceptions import AppError


def to_http_exception(exc: AppError) -> HTTPException:
    """Translate domain/service AppError into an HTTPException."""
    return HTTPException(status_code=exc.status_code, detail=exc.message)
