from __future__ import annotations

from pathlib import Path
from typing import List, Optional


class FileStorageRepository:
    """Filesystem repository for uploaded PDF resume binaries."""

    def __init__(self, upload_dir: Path):
        self.upload_dir = upload_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def path_for(self, resume_id: str) -> Path:
        return self.upload_dir / f"{resume_id}.pdf"

    def exists(self, resume_id: str) -> bool:
        return self.path_for(resume_id).exists()

    def save_pdf(self, resume_id: str, content: bytes) -> Path:
        path = self.path_for(resume_id)
        path.write_bytes(content)
        return path

    def read_pdf(self, resume_id: str) -> Optional[bytes]:
        path = self.path_for(resume_id)
        if not path.exists():
            return None
        return path.read_bytes()

    def delete_pdf(self, resume_id: str) -> bool:
        path = self.path_for(resume_id)
        if path.exists():
            path.unlink()
            return True
        return False

    def list_pdf_paths(self) -> List[Path]:
        return sorted(self.upload_dir.glob("*.pdf"))
