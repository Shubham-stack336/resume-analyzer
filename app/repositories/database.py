from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator, Set

from app.config import DEFAULT_DB_PATH

DB_PATH = DEFAULT_DB_PATH
_INITIALIZED_DBS: Set[Path] = set()


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    target_path = (db_path or DB_PATH).resolve()
    if target_path not in _INITIALIZED_DBS:
        init_db(target_path)

    target_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    target_path = (db_path or DB_PATH).resolve()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                filename TEXT,
                pages INTEGER NOT NULL,
                word_count INTEGER NOT NULL,
                ats_score INTEGER NOT NULL,
                candidate_name TEXT,
                email TEXT,
                raw_text TEXT NOT NULL,
                parsed_json TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS matches (
                id TEXT PRIMARY KEY,
                resume_id TEXT NOT NULL,
                job_title TEXT NOT NULL,
                job_description TEXT NOT NULL,
                match_score INTEGER NOT NULL,
                fit_verdict TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
        _INITIALIZED_DBS.add(target_path)
    finally:
        conn.close()
