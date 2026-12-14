from __future__ import annotations

import datetime
import re
from typing import Dict, List, Optional, Tuple

from app.data.skills_db import ACTION_VERBS, SKILLS_TAXONOMY
from app.schemas import ContactInfo, ParsedResume

SECTION_PATTERNS: Dict[str, List[str]] = {
    "Summary": [
        r"\bprofessional summary\b",
        r"\bsummary\b",
        r"\bprofile\b",
        r"\bcareer objective\b",
        r"\bobjective\b",
        r"\babout me\b",
    ],
    "Skills": [
        r"\btechnical skills\b",
        r"\bskills\b",
        r"\bcore competencies\b",
        r"\btechnologies\b",
        r"\btech stack\b",
    ],
    "Experience": [
        r"\bwork experience\b",
        r"\bprofessional experience\b",
        r"\bexperience\b",
        r"\binternships?\b",
        r"\bemployment history\b",
    ],
    "Projects": [
        r"\bprojects?\b",
        r"\bpersonal projects\b",
        r"\bacademic projects\b",
        r"\bkey projects\b",
    ],
    "Education": [
        r"\beducation\b",
        r"\bacademic background\b",
        r"\bqualifications?\b",
    ],
    "Certifications": [
        r"\bcertifications?\b",
        r"\blicenses?\b",
        r"\bcourses?\b",
        r"\btraining\b",
    ],
    "Achievements": [
        r"\bachievements?\b",
        r"\bawards?\b",
        r"\bhonors?\b",
        r"\bpublications?\b",
    ],
}

CORE_SECTIONS = ["Summary", "Skills", "Experience", "Projects", "Education"]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?:(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,5})"
)
LINKEDIN_URL_RE = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+/?", re.IGNORECASE
)
LINKEDIN_HANDLE_RE = re.compile(
    r"\blinkedin\s*[:|]\s*([A-Za-z0-9_-]{3,})", re.IGNORECASE
)
GITHUB_URL_RE = re.compile(
    r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_.-]+/?", re.IGNORECASE
)
GITHUB_HANDLE_RE = re.compile(
    r"\bgithub\s*[:|]\s*([A-Za-z0-9_.-]{2,})", re.IGNORECASE
)
URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)

METRIC_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*%|\$\s?\d[\d,]*(?:\.\d+)?[kKmMbB]?|₹\s?\d[\d,]*(?:\.\d+)?[kKlLcCrR]?|\b\d+(?:\.\d+)?\s*[xX]\b|\b\d{2,}\+?\s*(?:users|customers|clients|requests|ms|seconds|hours|days|projects|models|endpoints|records|students)\b)",
    re.IGNORECASE,
)

EDUCATION_LINE_RE = re.compile(
    r"\b(b\.?tech|b\.?e\.?|b\.?sc|bca|m\.?tech|m\.?e\.?|m\.?sc|mca|mba|ph\.?d|bachelor|master|diploma|high school|intermediate|10th|12th|university|institute|college|cgpa|gpa)\b",
    re.IGNORECASE,
)

ROLE_CONCAT_SPLIT_RE = re.compile(
    r"(?=[A-Z][a-z]+(?:\s|/)|Aspiring|Software|Full\s*Stack|Backend|Frontend|Data|AI|ML|Machine|Python|Java|Developer|Engineer|Analyst|Intern|Student)"
)


def _extract_candidate_name(lines: List[str]) -> Optional[str]:
    for line in lines[:6]:
        cleaned = line.strip()
        if not cleaned:
            continue
        # Skip pure dates/numbers/contact lines
        if re.fullmatch(r"[\d\s/.-]+", cleaned):
            continue
        if "@" in cleaned or "http" in cleaned.lower():
            continue
        if any(
            kw in cleaned.lower()
            for kw in ("personal details", "resume", "curriculum vitae", "date of birth")
        ):
            continue

        # Handle PDF text where name and headline concatenated without space,
        # e.g. "Shubham KumarAspiring AI/ML engineer"
        m_concat = re.match(
            r"^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})(?=(?:Aspiring|Software|Full|Back|Front|Data|AI|ML|Developer|Engineer|Analyst|Intern))",
            cleaned,
        )
        if m_concat:
            return m_concat.group(1).strip()

        # Trim after pipe/bullet if headline is on same line
        candidate = re.split(r"[|•·]", cleaned)[0].strip()
        words = candidate.split()
        if 1 <= len(words) <= 4 and all(
            re.match(r"^[A-Za-z.'-]+$", w) for w in words
        ):
            return candidate.title() if candidate.isupper() else candidate
    return None


def _extract_contact(text: str) -> ContactInfo:
    email_match = EMAIL_RE.search(text)
    email = email_match.group(0) if email_match else None

    phone: Optional[str] = None
    for pm in PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", pm.group(0))
        if 10 <= len(digits) <= 13:
            phone = pm.group(0).strip()
            break

    linkedin: Optional[str] = None
    lm = LINKEDIN_URL_RE.search(text)
    if lm:
        linkedin = lm.group(0)
    else:
        lh = LINKEDIN_HANDLE_RE.search(text)
        if lh:
            linkedin = f"linkedin.com/in/{lh.group(1)}"

    github: Optional[str] = None
    gm = GITHUB_URL_RE.search(text)
    if gm:
        github = gm.group(0)
    else:
        gh = GITHUB_HANDLE_RE.search(text)
        if gh:
            github = f"github.com/{gh.group(1)}"

    portfolio_links: List[str] = []
    for url in URL_RE.findall(text):
        low = url.lower()
        if "linkedin.com" in low or "github.com" in low:
            continue
        if url not in portfolio_links:
            portfolio_links.append(url)

    return ContactInfo(
        email=email,
        phone=phone,
        linkedin=linkedin,
        github=github,
        portfolio_links=portfolio_links[:5],
    )


def extract_skills(text: str) -> Tuple[Dict[str, List[str]], List[str]]:
    lower_text = text.lower()
    skills_by_category: Dict[str, List[str]] = {}
    all_skills: List[str] = []

    for category, skill_map in SKILLS_TAXONOMY.items():
        matched_in_cat: List[str] = []
        for canonical, aliases in skill_map.items():
            found = False
            for alias in aliases:
                pattern = r"(?<![A-Za-z0-9_])" + re.escape(alias) + r"(?![A-Za-z0-9_])"
                if re.search(pattern, lower_text):
                    found = True
                    break
            # Special safe check for single-letter languages C and R in skill lists
            if not found and canonical == "C":
                if re.search(r"(?:^|[\s,|/•(])C(?:$|[\s,|/•)])", text):
                    found = True
            if not found and canonical == "R":
                if re.search(r"(?:^|[\s,|/•(])R(?:$|[\s,|/•)])", text):
                    found = True

            if found:
                matched_in_cat.append(canonical)
                if canonical not in all_skills:
                    all_skills.append(canonical)

        if matched_in_cat:
            skills_by_category[category] = matched_in_cat

    return skills_by_category, all_skills


def _detect_sections(text: str) -> Tuple[List[str], List[str]]:
    lower_text = text.lower()
    found: List[str] = []
    for section, patterns in SECTION_PATTERNS.items():
        if any(re.search(p, lower_text) for p in patterns):
            found.append(section)
    missing = [s for s in CORE_SECTIONS if s not in found]
    return found, missing


def _estimate_experience_years(lines: List[str], text: str) -> Tuple[float, str]:
    # Check explicit mentions like "3+ years of experience"
    explicit_matches = re.findall(
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)",
        text,
        flags=re.IGNORECASE,
    )
    max_explicit = max((float(x) for x in explicit_matches), default=0.0)

    # Check date ranges in non-education lines
    current_year = datetime.datetime.now().year
    total_range_years = 0.0
    date_range_re = re.compile(
        r"\b(20\d{2}|19\d{2})\s*(?:-|–|to)\s*(20\d{2}|present|current|now)\b",
        re.IGNORECASE,
    )
    for line in lines:
        if EDUCATION_LINE_RE.search(line):
            continue
        for start_s, end_s in date_range_re.findall(line):
            start_y = int(start_s)
            end_y = (
                current_year
                if end_s.lower() in {"present", "current", "now"}
                else int(end_s)
            )
            if 1990 <= start_y <= end_y <= current_year + 1:
                span = max(0.5, float(end_y - start_y))
                if span <= 15:
                    total_range_years += span

    years = round(min(max(max_explicit, total_range_years), 30.0), 1)
    if years <= 0.5:
        level = "Entry-Level / Fresher"
    elif years <= 2.0:
        level = "Junior (1-2 yrs)"
    elif years <= 5.0:
        level = "Mid-Level (3-5 yrs)"
    else:
        level = "Senior (5+ yrs)"
    return years, level


def _extract_education(lines: List[str]) -> List[str]:
    edu_lines: List[str] = []
    for line in lines:
        cleaned = line.strip()
        if len(cleaned) < 4 or len(cleaned) > 160:
            continue
        if EDUCATION_LINE_RE.search(cleaned):
            if cleaned not in edu_lines:
                edu_lines.append(cleaned)
    return edu_lines[:6]


def parse_resume_text(text: str) -> ParsedResume:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    contact = _extract_contact(text)
    candidate_name = _extract_candidate_name(lines)
    sections_found, missing_sections = _detect_sections(text)
    skills_by_category, all_skills = extract_skills(text)
    education = _extract_education(lines)
    years, level = _estimate_experience_years(lines, text)

    lower_text = text.lower()
    action_verbs_found = [
        verb
        for verb in ACTION_VERBS
        if re.search(rf"\b{re.escape(verb)}\b", lower_text)
    ]

    metrics_found = list(dict.fromkeys(m.strip() for m in METRIC_RE.findall(text)))

    word_count = len(re.findall(r"\b\w+\b", text))
    bullet_count = sum(
        1
        for ln in lines
        if ln.startswith(("-", "•", "*", "▪", "◦", "–"))
    )

    return ParsedResume(
        candidate_name=candidate_name,
        contact=contact,
        sections_found=sections_found,
        missing_sections=missing_sections,
        skills_by_category=skills_by_category,
        all_skills=all_skills,
        education=education,
        estimated_experience_years=years,
        experience_level=level,
        action_verbs_found=action_verbs_found,
        metrics_found=metrics_found[:15],
        word_count=word_count,
        line_count=len(lines),
        bullet_count=bullet_count,
    )
