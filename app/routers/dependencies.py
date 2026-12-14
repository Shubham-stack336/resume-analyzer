from __future__ import annotations

from pathlib import Path

from fastapi import Depends

from app.controllers.match_controller import MatchController
from app.controllers.resume_controller import ResumeController
from app.repositories import database
from app.repositories.file_repository import FileStorageRepository
from app.repositories.match_repository import MatchRepository
from app.repositories.resume_repository import ResumeRepository
from app.services.match_service import MatchService
from app.services.resume_service import ResumeService

from app.config import DEFAULT_UPLOAD_DIR

UPLOAD_DIR = DEFAULT_UPLOAD_DIR


def get_resume_repository() -> ResumeRepository:
    return ResumeRepository(db_path=database.DB_PATH)


def get_match_repository() -> MatchRepository:
    return MatchRepository(db_path=database.DB_PATH)


def get_file_repository() -> FileStorageRepository:
    return FileStorageRepository(upload_dir=UPLOAD_DIR)


def get_resume_service(
    resume_repo: ResumeRepository = Depends(get_resume_repository),
    file_repo: FileStorageRepository = Depends(get_file_repository),
) -> ResumeService:
    return ResumeService(resume_repo=resume_repo, file_repo=file_repo)


def get_match_service(
    resume_service: ResumeService = Depends(get_resume_service),
    match_repo: MatchRepository = Depends(get_match_repository),
) -> MatchService:
    return MatchService(resume_service=resume_service, match_repo=match_repo)


def get_resume_controller(
    resume_service: ResumeService = Depends(get_resume_service),
) -> ResumeController:
    return ResumeController(service=resume_service)


def get_match_controller(
    match_service: MatchService = Depends(get_match_service),
) -> MatchController:
    return MatchController(service=match_service)
