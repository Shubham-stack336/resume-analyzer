from __future__ import annotations

import datetime
from pathlib import Path
from typing import List
from uuid import uuid4

from app.repositories.database import get_connection
from app.schemas import JobMatchResponse, MatchHistoryItem


class MatchRepository:
    """Data access repository for job matching results in SQLite."""

    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path

    def save(
        self,
        resume_id: str,
        job_title: str,
        job_description: str,
        result: JobMatchResponse,
    ) -> str:
        match_id = str(uuid4())
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        result_with_id = result.model_copy(update={"match_id": match_id})
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO matches (
                    id, resume_id, job_title, job_description,
                    match_score, fit_verdict, result_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    match_id,
                    resume_id,
                    job_title,
                    job_description,
                    result.match_score,
                    result.fit_verdict,
                    result_with_id.model_dump_json(),
                    now,
                ),
            )
        return match_id

    def list_by_resume_id(self, resume_id: str) -> List[MatchHistoryItem]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, resume_id, job_title, match_score, fit_verdict, created_at
                FROM matches
                WHERE resume_id = ?
                ORDER BY created_at DESC
                """,
                (resume_id,),
            ).fetchall()
        return [
            MatchHistoryItem(
                match_id=r["id"],
                resume_id=r["resume_id"],
                job_title=r["job_title"],
                match_score=r["match_score"],
                fit_verdict=r["fit_verdict"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
