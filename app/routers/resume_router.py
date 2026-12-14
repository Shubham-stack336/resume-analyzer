from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile

from app.controllers.resume_controller import ResumeController
from app.routers.dependencies import get_resume_controller
from app.schemas import (
    FullResumeAnalysisResponse,
    ResumeSummaryItem,
    ResumeTextResponse,
    ResumeUploadResponse,
)

router = APIRouter(tags=["Resumes"])


@router.post("/upload-resume", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    controller: ResumeController = Depends(get_resume_controller),
):
    return await controller.upload_resume(file)


@router.get("/resume/{resume_id}/text", response_model=ResumeTextResponse)
def get_resume_text(
    resume_id: UUID,
    controller: ResumeController = Depends(get_resume_controller),
):
    return controller.get_resume_text(resume_id)


@router.get("/resume/{resume_id}/analyze", response_model=FullResumeAnalysisResponse)
def analyze_saved_resume(
    resume_id: UUID,
    controller: ResumeController = Depends(get_resume_controller),
):
    return controller.analyze_resume(resume_id)


@router.get("/api/resumes", response_model=list[ResumeSummaryItem])
def get_all_resumes(
    controller: ResumeController = Depends(get_resume_controller),
):
    return controller.list_resumes()


@router.delete("/api/resumes/{resume_id}")
def remove_resume(
    resume_id: UUID,
    controller: ResumeController = Depends(get_resume_controller),
):
    return controller.delete_resume(resume_id)
