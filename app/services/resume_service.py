from __future__ import annotations

from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from app.exceptions import NotFoundError
from app.repositories.file_repository import FileStorageRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas import (
    FullResumeAnalysisResponse,
    ResumeSummaryItem,
    ResumeTextResponse,
    ResumeUploadResponse,
)
from app.services.analyzer import analyze_resume
from app.services.pdf_extractor import (
    extract_text_from_pdf_bytes,
    validate_pdf_bytes,
)
from app.services.resume_parser import parse_resume_text


class ResumeService:
    """Business logic service for resume ingestion, parsing, and ATS scoring."""

    def __init__(
        self,
        resume_repo: ResumeRepository,
        file_repo: FileStorageRepository,
    ):
        self.resume_repo = resume_repo
        self.file_repo = file_repo

    def upload_and_analyze(
        self, filename: Optional[str], content: bytes
    ) -> ResumeUploadResponse:
        validate_pdf_bytes(content)
        pages, text = extract_text_from_pdf_bytes(content)

        resume_id = str(uuid4())
        self.file_repo.save_pdf(resume_id, content)

        parsed = parse_resume_text(text)
        analysis = analyze_resume(parsed, pages=pages)

        self.resume_repo.save(
            resume_id=resume_id,
            filename=filename,
            pages=pages,
            raw_text=text,
            parsed=parsed,
            analysis=analysis,
        )

        return ResumeUploadResponse(
            resume_id=resume_id,
            filename=filename,
            pages=pages,
            candidate_name=parsed.candidate_name,
            ats_score=analysis.ats_score,
            grade=analysis.grade,
            skills_count=len(parsed.all_skills),
            message="Resume uploaded and analyzed successfully.",
        )

    def get_or_extract_record(self, resume_id: UUID) -> Dict[str, Any]:
        rid = str(resume_id)
        record = self.resume_repo.get_by_id(rid)
        if record is not None:
            return record

        content = self.file_repo.read_pdf(rid)
        if content is None:
            raise NotFoundError("Resume not found.")

        pages, text = extract_text_from_pdf_bytes(content)
        parsed = parse_resume_text(text)
        analysis = analyze_resume(parsed, pages=pages)
        filename = self.file_repo.path_for(rid).name
        self.resume_repo.save(
            resume_id=rid,
            filename=filename,
            pages=pages,
            raw_text=text,
            parsed=parsed,
            analysis=analysis,
        )
        loaded = self.resume_repo.get_by_id(rid)
        if loaded is None:
            raise NotFoundError("Resume not found.")
        return loaded

    def get_resume_text(self, resume_id: UUID) -> ResumeTextResponse:
        record = self.get_or_extract_record(resume_id)
        return ResumeTextResponse(
            resume_id=str(resume_id),
            pages=record["pages"],
            text=record["raw_text"],
        )

    def get_full_analysis(self, resume_id: UUID) -> FullResumeAnalysisResponse:
        record = self.get_or_extract_record(resume_id)
        raw_text = record["raw_text"]
        preview = raw_text[:1500] + ("..." if len(raw_text) > 1500 else "")
        return FullResumeAnalysisResponse(
            resume_id=record["resume_id"],
            filename=record["filename"],
            pages=record["pages"],
            parsed=record["parsed"],
            analysis=record["analysis"],
            raw_text_preview=preview,
        )

    def list_resumes(self) -> List[ResumeSummaryItem]:
        return self.resume_repo.list_all()

    def delete_resume(self, resume_id: UUID) -> dict:
        rid = str(resume_id)
        deleted_db = self.resume_repo.delete(rid)
        deleted_file = self.file_repo.delete_pdf(rid)
        if not deleted_db and not deleted_file:
            raise NotFoundError("Resume not found.")
        return {"deleted": True, "resume_id": rid}

    def sync_existing_uploads(self) -> None:
        """Index any pre-existing PDFs in uploads/ that are not yet in SQLite."""
        for pdf_path in self.file_repo.list_pdf_paths():
            resume_id = pdf_path.stem
            try:
                UUID(resume_id)
            except ValueError:
                continue
            if self.resume_repo.get_by_id(resume_id) is not None:
                continue
            try:
                content = pdf_path.read_bytes()
                pages, text = extract_text_from_pdf_bytes(content)
                parsed = parse_resume_text(text)
                analysis = analyze_resume(parsed, pages=pages)
                self.resume_repo.save(
                    resume_id=resume_id,
                    filename=pdf_path.name,
                    pages=pages,
                    raw_text=text,
                    parsed=parsed,
                    analysis=analysis,
                )
            except Exception:
                continue
