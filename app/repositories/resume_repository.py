from __future__ import annotations

import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.repositories.database import get_connection
from app.schemas import ATSAnalysis, ParsedResume, ResumeSummaryItem


class ResumeRepository:
    """Data access repository for parsed resumes in SQLite."""

    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path

    def save(
        self,
        resume_id: str,
        filename: Optional[str],
        pages: int,
        raw_text: str,
        parsed: ParsedResume,
        analysis: ATSAnalysis,
    ) -> None:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO resumes (
                    id, filename, pages, word_count, ats_score,
                    candidate_name, email, raw_text, parsed_json, analysis_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    resume_id,
                    filename,
                    pages,
                    parsed.word_count,
                    analysis.ats_score,
                    parsed.candidate_name,
                    parsed.contact.email,
                    raw_text,
                    parsed.model_dump_json(),
                    analysis.model_dump_json(),
                    now,
                ),
            )

    def get_by_id(self, resume_id: str) -> Optional[Dict[str, Any]]:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM resumes WHERE id = ?", (resume_id,)
            ).fetchone()
        if not row:
            return None
        return {
            "resume_id": row["id"],
            "filename": row["filename"],
            "pages": row["pages"],
            "word_count": row["word_count"],
            "ats_score": row["ats_score"],
            "candidate_name": row["candidate_name"],
            "email": row["email"],
            "raw_text": row["raw_text"],
            "parsed": ParsedResume.model_validate_json(row["parsed_json"]),
            "analysis": ATSAnalysis.model_validate_json(row["analysis_json"]),
            "created_at": row["created_at"],
        }

    def list_all(self) -> List[ResumeSummaryItem]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, filename, candidate_name, email, pages, word_count, ats_score, created_at
                FROM resumes
                ORDER BY created_at DESC
                """
            ).fetchall()
        return [
            ResumeSummaryItem(
                resume_id=r["id"],
                filename=r["filename"],
                candidate_name=r["candidate_name"],
                email=r["email"],
                pages=r["pages"],
                word_count=r["word_count"],
                ats_score=r["ats_score"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def delete(self, resume_id: str) -> bool:
        with get_connection(self.db_path) as conn:
            conn.execute("DELETE FROM matches WHERE resume_id = ?", (resume_id,))
            cur = conn.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
            return cur.rowcount > 0
