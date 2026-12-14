from __future__ import annotations

from typing import Dict, List
from uuid import UUID

from fastapi import UploadFile

from app.controllers.base import to_http_exception
from app.exceptions import AppError
from app.schemas import JobMatchRequest, JobMatchResponse, MatchHistoryItem
from app.services.match_service import MatchService


class MatchController:
    """Controller handling HTTP input/output for job matching endpoints."""

    def __init__(self, service: MatchService):
        self.service = service

    def match_job(self, payload: JobMatchRequest) -> JobMatchResponse:
        try:
            return self.service.match_job(payload)
        except AppError as exc:
            raise to_http_exception(exc) from exc

    async def analyze_and_match(
        self,
        file: UploadFile,
        job_description: str,
        job_title: str,
    ) -> Dict[str, object]:
        content = await file.read()
        try:
            return self.service.analyze_and_match(
                filename=file.filename,
                content=content,
                job_description=job_description,
                job_title=job_title,
            )
        except AppError as exc:
            raise to_http_exception(exc) from exc

    def get_resume_matches(self, resume_id: UUID) -> List[MatchHistoryItem]:
        try:
            return self.service.get_resume_matches(resume_id)
        except AppError as exc:
            raise to_http_exception(exc) from exc

    def get_sample_jds(self) -> List[Dict[str, str]]:
        return self.service.get_sample_jds()
