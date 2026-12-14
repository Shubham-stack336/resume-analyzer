from __future__ import annotations

from typing import Dict, List, Optional
from uuid import UUID

from app.data.skills_db import SAMPLE_JOB_DESCRIPTIONS
from app.exceptions import ValidationError
from app.repositories.match_repository import MatchRepository
from app.schemas import JobMatchRequest, JobMatchResponse, MatchHistoryItem
from app.services.matcher import match_resume_to_job
from app.services.resume_service import ResumeService


class MatchService:
    """Business logic service for matching resumes against job descriptions."""

    def __init__(
        self,
        resume_service: ResumeService,
        match_repo: MatchRepository,
    ):
        self.resume_service = resume_service
        self.match_repo = match_repo

    def match_job(self, payload: JobMatchRequest) -> JobMatchResponse:
        resume_text = (payload.resume_text or "").strip()
        rid: Optional[str] = None

        if payload.resume_id:
            try:
                uid = UUID(payload.resume_id)
            except ValueError as exc:
                raise ValidationError("Invalid resume_id UUID.") from exc
            record = self.resume_service.get_or_extract_record(uid)
            resume_text = record["raw_text"]
            rid = record["resume_id"]

        if not resume_text:
            raise ValidationError(
                "Provide either a valid resume_id or non-empty resume_text."
            )

        result = match_resume_to_job(
            resume_text=resume_text,
            job_description=payload.job_description,
            job_title=payload.job_title or "Target Role",
            resume_id=rid,
        )

        if rid:
            match_id = self.match_repo.save(
                resume_id=rid,
                job_title=result.job_title,
                job_description=payload.job_description,
                result=result,
            )
            result = result.model_copy(update={"match_id": match_id})

        return result

    def analyze_and_match(
        self,
        filename: Optional[str],
        content: bytes,
        job_description: str,
        job_title: str = "Target Role",
    ) -> Dict[str, object]:
        uploaded = self.resume_service.upload_and_analyze(filename, content)
        record = self.resume_service.get_or_extract_record(UUID(uploaded.resume_id))
        match_result = match_resume_to_job(
            resume_text=record["raw_text"],
            job_description=job_description,
            job_title=job_title,
            resume_id=uploaded.resume_id,
        )
        match_id = self.match_repo.save(
            resume_id=uploaded.resume_id,
            job_title=match_result.job_title,
            job_description=job_description,
            result=match_result,
        )
        return {
            "resume_id": uploaded.resume_id,
            "filename": uploaded.filename,
            "parsed": record["parsed"],
            "analysis": record["analysis"],
            "match": match_result.model_copy(update={"match_id": match_id}),
        }

    def get_resume_matches(self, resume_id: UUID) -> List[MatchHistoryItem]:
        self.resume_service.get_or_extract_record(resume_id)
        return self.match_repo.list_by_resume_id(str(resume_id))

    @staticmethod
    def get_sample_jds() -> List[Dict[str, str]]:
        return SAMPLE_JOB_DESCRIPTIONS
