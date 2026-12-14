from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.controllers.match_controller import MatchController
from app.routers.dependencies import get_match_controller
from app.schemas import JobMatchRequest, JobMatchResponse, MatchHistoryItem

router = APIRouter(tags=["Job Matching"])


@router.post("/match-job", response_model=JobMatchResponse)
def match_job(
    payload: JobMatchRequest,
    controller: MatchController = Depends(get_match_controller),
):
    return controller.match_job(payload)


@router.post("/analyze-and-match")
async def analyze_and_match(
    file: UploadFile = File(...),
    job_description: str = Form(..., min_length=20),
    job_title: str = Form("Target Role"),
    controller: MatchController = Depends(get_match_controller),
):
    return await controller.analyze_and_match(
        file=file,
        job_description=job_description,
        job_title=job_title,
    )


@router.get("/api/resumes/{resume_id}/matches", response_model=list[MatchHistoryItem])
def get_resume_matches(
    resume_id: UUID,
    controller: MatchController = Depends(get_match_controller),
):
    return controller.get_resume_matches(resume_id)


@router.get("/api/sample-jds")
def get_sample_jds(
    controller: MatchController = Depends(get_match_controller),
):
    return controller.get_sample_jds()
