from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app import main
from app.exceptions import NotFoundError, ValidationError
from app.repositories import (
    FileStorageRepository,
    MatchRepository,
    ResumeRepository,
    database,
)
from app.routers import dependencies
from app.services import MatchService, ResumeService
from app.services.analyzer import analyze_resume
from app.services.matcher import match_resume_to_job
from app.services.resume_parser import parse_resume_text


SAMPLE_RESUME_TEXT = """
Aarav Sharma
aarav.sharma@example.com | +91 9876543210 | linkedin.com/in/aaravsharma | github.com/aaravdev

PROFESSIONAL SUMMARY
Full Stack and AI/ML Engineer with 3+ years of experience building scalable REST APIs and LLM pipelines.

TECHNICAL SKILLS
Python, JavaScript, TypeScript, C++, FastAPI, React, Next.js, Node.js, PostgreSQL, Redis, Docker, AWS, PyTorch, LangChain, RAG, Git

EXPERIENCE
Software Engineer | TechCorp (2022 - Present)
- Engineered FastAPI microservices serving 50,000+ users and reduced API latency by 42%.
- Built a RAG chatbot using LangChain and PostgreSQL pgvector, improving retrieval accuracy by 28%.
- Automated CI/CD workflows with Docker and GitHub Actions.

PROJECTS
Resume Analyzer
- Developed an NLP resume matcher in Python and React with 95% test coverage.

EDUCATION
B.Tech in Computer Science, IIIT Delhi (2018 - 2022) - CGPA 8.7
"""


def _build_minimal_pdf(text: str) -> bytes:
    """Create a valid minimal single-page PDF containing the given ASCII text."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    lines = [ln.strip() for ln in escaped.splitlines() if ln.strip()]
    stream_cmds = ["BT", "/F1 11 Tf", "50 750 Td", "14 TL"]
    for idx, ln in enumerate(lines[:35]):
        if idx == 0:
            stream_cmds.append(f"({ln}) Tj")
        else:
            stream_cmds.append(f"T* ({ln}) Tj")
    stream_cmds.append("ET")
    stream_bytes = "\n".join(stream_cmds).encode("latin-1", errors="ignore")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
        ),
        (
            f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        ),
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return bytes(pdf)


class TestResumeDomainAndServices(unittest.TestCase):
    def test_parser_extracts_contact_skills_and_metrics(self):
        parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
        self.assertEqual(parsed.candidate_name, "Aarav Sharma")
        self.assertEqual(parsed.contact.email, "aarav.sharma@example.com")
        self.assertIn("linkedin.com/in/aaravsharma", parsed.contact.linkedin or "")
        self.assertIn("github.com/aaravdev", parsed.contact.github or "")
        self.assertIn("C++", parsed.all_skills)
        self.assertIn("FastAPI", parsed.all_skills)
        self.assertIn("Node.js", parsed.all_skills)
        self.assertIn("RAG", parsed.all_skills)
        self.assertGreaterEqual(len(parsed.metrics_found), 3)
        self.assertGreaterEqual(parsed.estimated_experience_years, 3.0)

    def test_analyzer_scores_strong_resume_high(self):
        parsed = parse_resume_text(SAMPLE_RESUME_TEXT)
        analysis = analyze_resume(parsed, pages=1)
        self.assertGreaterEqual(analysis.ats_score, 80)
        self.assertIn(analysis.grade, {"A+", "A"})
        self.assertTrue(len(analysis.suggested_roles) > 0)

    def test_job_matcher_identifies_matched_and_missing_skills(self):
        jd = (
            "We need a Backend Engineer skilled in Python, FastAPI, PostgreSQL, "
            "Docker, Kubernetes, and GraphQL with CI/CD experience."
        )
        res = match_resume_to_job(
            resume_text=SAMPLE_RESUME_TEXT,
            job_description=jd,
            job_title="Backend Engineer",
        )
        self.assertIn("Python", res.matched_skills)
        self.assertIn("FastAPI", res.matched_skills)
        self.assertIn("Docker", res.matched_skills)
        self.assertIn("Kubernetes", res.missing_skills)
        self.assertIn("GraphQL", res.missing_skills)
        self.assertGreater(res.match_score, 45)

    def test_service_layer_raises_domain_errors_without_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_path = tmp_path / "svc.db"
            database.init_db(db_path)

            resume_repo = ResumeRepository(db_path=db_path)
            match_repo = MatchRepository(db_path=db_path)
            file_repo = FileStorageRepository(upload_dir=tmp_path / "uploads")
            resume_service = ResumeService(resume_repo=resume_repo, file_repo=file_repo)
            match_service = MatchService(resume_service=resume_service, match_repo=match_repo)

            with self.assertRaises(ValidationError):
                resume_service.upload_and_analyze("bad.txt", b"not-a-pdf")

            with self.assertRaises(NotFoundError):
                resume_service.get_resume_text(uuid4())

            uploaded = resume_service.upload_and_analyze(
                "aarav.pdf", _build_minimal_pdf(SAMPLE_RESUME_TEXT)
            )
            self.assertEqual(len(resume_service.list_resumes()), 1)
            history = match_service.get_resume_matches(UUID(uploaded.resume_id))
            self.assertEqual(history, [])


class TestResumeAPI(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        tmp_path = Path(self.tmp_dir.name)
        self.orig_db = database.DB_PATH
        self.orig_upload = dependencies.UPLOAD_DIR

        database.DB_PATH = tmp_path / "test.db"
        dependencies.UPLOAD_DIR = tmp_path / "uploads"
        dependencies.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        database.init_db()
        self.client = TestClient(main.app)

    def tearDown(self):
        database.DB_PATH = self.orig_db
        dependencies.UPLOAD_DIR = self.orig_upload
        self.tmp_dir.cleanup()

    def test_health_and_homepage(self):
        r_health = self.client.get("/health")
        self.assertEqual(r_health.status_code, 200)
        self.assertEqual(r_health.json()["status"], "ok")

        r_home = self.client.get(
            "/", headers={"Origin": "https://resume-analyzer.vercel.app"}
        )
        self.assertEqual(r_home.status_code, 200)
        self.assertIn("Resume Analyzer", r_home.text)
        self.assertEqual(r_home.headers.get("access-control-allow-origin"), "*")

        r_cfg = self.client.get("/config.js")
        self.assertEqual(r_cfg.status_code, 200)
        self.assertIn("API_BASE_URL", r_cfg.text)

        r_fav = self.client.get("/favicon.ico")
        self.assertEqual(r_fav.status_code, 200)
        self.assertGreater(len(r_fav.content), 100)

        r_manifest = self.client.get("/site.webmanifest")
        self.assertEqual(r_manifest.status_code, 200)
        self.assertIn("MIRAI AI", r_manifest.text)

    def test_vercel_entrypoint_exports_app(self):
        from api.index import app as vercel_app

        self.assertIs(vercel_app, main.app)

    def test_reject_non_pdf_and_missing_resume(self):
        r_bad = self.client.post(
            "/upload-resume",
            files={"file": ("notes.txt", b"not a pdf", "text/plain")},
        )
        self.assertEqual(r_bad.status_code, 400)

        r_404 = self.client.get(f"/resume/{uuid4()}/text")
        self.assertEqual(r_404.status_code, 404)

    def test_full_upload_analyze_match_history_delete_flow(self):
        pdf_bytes = _build_minimal_pdf(SAMPLE_RESUME_TEXT)
        r_up = self.client.post(
            "/upload-resume",
            files={"file": ("aarav_resume.pdf", pdf_bytes, "application/pdf")},
        )
        self.assertEqual(r_up.status_code, 200, r_up.text)
        up_data = r_up.json()
        rid = up_data["resume_id"]
        self.assertGreaterEqual(up_data["ats_score"], 75)

        r_text = self.client.get(f"/resume/{rid}/text")
        self.assertEqual(r_text.status_code, 200)
        self.assertIn("FastAPI", r_text.json()["text"])

        r_analyze = self.client.get(f"/resume/{rid}/analyze")
        self.assertEqual(r_analyze.status_code, 200)
        self.assertIn("Python", r_analyze.json()["parsed"]["all_skills"])

        r_match = self.client.post(
            "/match-job",
            json={
                "resume_id": rid,
                "job_title": "AI / ML Engineer",
                "job_description": (
                    "Seeking AI/ML Engineer with Python, PyTorch, LangChain, RAG, "
                    "FastAPI, Docker, and Kubernetes experience."
                ),
            },
        )
        self.assertEqual(r_match.status_code, 200, r_match.text)
        match_data = r_match.json()
        self.assertIn("LangChain", match_data["matched_skills"])
        self.assertIn("Kubernetes", match_data["missing_skills"])

        r_hist = self.client.get(f"/api/resumes/{rid}/matches")
        self.assertEqual(r_hist.status_code, 200)
        self.assertEqual(len(r_hist.json()), 1)

        r_list = self.client.get("/api/resumes")
        self.assertEqual(r_list.status_code, 200)
        self.assertEqual(len(r_list.json()), 1)

        r_del = self.client.delete(f"/api/resumes/{rid}")
        self.assertEqual(r_del.status_code, 200)
        self.assertEqual(len(self.client.get("/api/resumes").json()), 0)

    def test_analyze_and_match_one_shot(self):
        pdf_bytes = _build_minimal_pdf(SAMPLE_RESUME_TEXT)
        r = self.client.post(
            "/analyze-and-match",
            files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
            data={
                "job_title": "Backend Python Developer",
                "job_description": "Looking for Python, FastAPI, PostgreSQL, Redis, Docker developer.",
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertIn("analysis", body)
        self.assertIn("match", body)
        self.assertGreaterEqual(body["match"]["match_score"], 70)
