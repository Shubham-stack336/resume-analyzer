from __future__ import annotations

import io
import re
from typing import Tuple

from pypdf import PdfReader

from app.exceptions import (
    PayloadTooLargeError,
    UnprocessableResumeError,
    ValidationError,
)

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_pdf_bytes(content: bytes) -> None:
    if not content:
        raise ValidationError("Empty file uploaded.")
    if not content.startswith(b"%PDF"):
        raise ValidationError(
            "Only valid PDF files are allowed (Sirf PDF file allowed hai)."
        )
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise PayloadTooLargeError(
            "File size exceeds 5 MB limit (File 5 MB se badi hai)."
        )


def _clean_extracted_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_pdf_bytes(content: bytes) -> Tuple[int, str]:
    try:
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            raise UnprocessableResumeError(
                "Encrypted/password-protected PDFs are not supported."
            )
        pages = [page.extract_text() or "" for page in reader.pages]
    except UnprocessableResumeError:
        raise
    except Exception as exc:
        raise UnprocessableResumeError(
            f"Could not read PDF file: {exc}"
        ) from exc

    text = _clean_extracted_text("\n".join(pages))
    if not text:
        raise UnprocessableResumeError(
            "Could not extract text from PDF (PDF se text nahi nikla)."
        )
    return len(pages), text
