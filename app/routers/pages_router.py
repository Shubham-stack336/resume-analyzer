from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.config import FRONTEND_DIR

router = APIRouter(tags=["Pages & Health"])


@router.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html", media_type="text/html")


@router.get("/config.js")
def frontend_config():
    return FileResponse(
        FRONTEND_DIR / "config.js", media_type="application/javascript"
    )


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "Resume Analyzer + Job Matcher"}
