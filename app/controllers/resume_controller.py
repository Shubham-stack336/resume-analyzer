from __future__ import annotations

from typing import List
from uuid import UUID

from fastapi import UploadFile

from app.controllers.base import to_http_exception
from app.exceptions import AppError
from app.schemas import (
    FullResumeAnalysisResponse,
    ResumeSummaryItem,
    ResumeTextResponse,
    ResumeUploadResponse,
)
from app.services.resume_service import ResumeService


class ResumeController:
    """Controller handling HTTP input/output for resume endpoints."""

    def __init__(self, service: ResumeService):
        self.service = service

    async def upload_resume(self, file: UploadFile) -> ResumeUploadResponse:
        content = await file.read()
        try:
            return self.service.upload_and_analyze(file.filename, content)
        except AppError as exc:
            raise to_http_exception(exc) from exc

    def get_resume_text(self, resume_id: UUID) -> ResumeTextResponse:
        try:
            return self.service.get_resume_text(resume_id)
        except AppError as exc:
            raise to_http_exception(exc) from exc

    def analyze_resume(self, resume_id: UUID) -> FullResumeAnalysisResponse:
        try:
            return self.service.get_full_analysis(resume_id)
        except AppError as exc:
            raise to_http_exception(exc) from exc

    def list_resumes(self) -> List[ResumeSummaryItem]:
        return self.service.list_resumes()

    def delete_resume(self, resume_id: UUID) -> dict:
        try:
            return self.service.delete_resume(resume_id)
        except AppError as exc:
            raise to_http_exception(exc) from exc
