from __future__ import annotations

import os
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent
IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

# Vercel serverless filesystem is read-only outside /tmp
_DEFAULT_RUNTIME_DIR = (
    Path("/tmp/resume-analyzer") if IS_VERCEL else BASE_DIR
)

RUNTIME_DIR = Path(os.getenv("APP_DATA_DIR", str(_DEFAULT_RUNTIME_DIR)))
DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", str(RUNTIME_DIR / "data" / "resume_analyzer.db")))
DEFAULT_UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(RUNTIME_DIR / "uploads")))
FRONTEND_DIR = BASE_DIR / "frontend"


def get_cors_origins() -> List[str]:
    raw = os.getenv("CORS_ORIGINS", "*").strip()
    if not raw or raw == "*":
        return ["*"]
    return [origin.strip() for origin in raw.split(",") if origin.strip()]
