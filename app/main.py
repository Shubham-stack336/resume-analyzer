from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import FRONTEND_DIR, get_cors_origins
from app.repositories import database
from app.routers import match_router, pages_router, resume_router
from app.routers.dependencies import (
    get_file_repository,
    get_resume_repository,
    get_resume_service,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.init_db()
    resume_service = get_resume_service(
        resume_repo=get_resume_repository(),
        file_repo=get_file_repository(),
    )
    resume_service.sync_existing_uploads()
    yield


app = FastAPI(
    title="Resume Analyzer + Job Matcher",
    description="4-Layer Architecture (Router -> Controller -> Service -> Repository) ATS Resume Analyzer & Job Matcher",
    version="1.2.0",
    lifespan=lifespan,
)

cors_origins = get_cors_origins()
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=cors_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR / "static")),
    name="static",
)

app.include_router(pages_router)
app.include_router(resume_router)
app.include_router(match_router)
