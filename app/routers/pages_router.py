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


@router.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(FRONTEND_DIR / "favicon.ico", media_type="image/x-icon")


@router.get("/site.webmanifest", include_in_schema=False)
def webmanifest():
    return FileResponse(
        FRONTEND_DIR / "site.webmanifest", media_type="application/manifest+json"
    )


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "Resume Analyzer + Job Matcher"}
