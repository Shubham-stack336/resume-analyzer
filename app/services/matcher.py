from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Set

from app.schemas import JobMatchResponse
from app.services.resume_parser import extract_skills

STOPWORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "can", "may", "might", "must", "we", "you", "our", "your", "they", "their",
    "this", "that", "these", "those", "it", "its", "if", "then", "than", "into",
    "about", "over", "after", "before", "such", "more", "most", "other", "all",
    "any", "both", "each", "few", "many", "some", "no", "not", "only", "own",
    "same", "so", "too", "very", "just", "also", "well", "strong", "experience",
    "skills", "required", "preferred", "looking", "seeking", "hiring", "role",
    "work", "working", "team", "using", "build", "building", "knowledge", "good",
    "ability", "years", "year", "plus", "etc", "including", "hands", "bonus",
}


def _tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", text.lower())
    cleaned = [t.strip(".-") for t in tokens]
    return [t for t in cleaned if len(t) >= 2 and t not in STOPWORDS]


def _tfidf_cosine_similarity(text_a: str, text_b: str) -> float:
    tokens_a = _tokenize(text_a)
    tokens_b = _tokenize(text_b)
    if not tokens_a or not tokens_b:
        return 0.0

    # Include unigrams + bigrams for better phrase matching
    bigrams_a = [f"{tokens_a[i]}_{tokens_a[i+1]}" for i in range(len(tokens_a) - 1)]
    bigrams_b = [f"{tokens_b[i]}_{tokens_b[i+1]}" for i in range(len(tokens_b) - 1)]

    tf_a = Counter(tokens_a + bigrams_a)
    tf_b = Counter(tokens_b + bigrams_b)

    vocab = set(tf_a.keys()) | set(tf_b.keys())
    # 2-document IDF with smoothing
    vec_a: Dict[str, float] = {}
    vec_b: Dict[str, float] = {}
    for term in vocab:
        df = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        idf = math.log((2 + 1) / (df + 1)) + 1.0
        if term in tf_a:
            vec_a[term] = (1 + math.log(tf_a[term])) * idf
        if term in tf_b:
            vec_b[term] = (1 + math.log(tf_b[term])) * idf

    dot = sum(vec_a[t] * vec_b.get(t, 0.0) for t in vec_a)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def _extract_top_keywords(text: str, limit: int = 18) -> List[str]:
    counts = Counter(_tokenize(text))
    return [word for word, _ in counts.most_common(limit)]


def _verdict(score: int) -> str:
    if score >= 80:
        return "Excellent Match"
    if score >= 65:
        return "Strong Match"
    if score >= 45:
        return "Moderate Match"
    return "Low Match"


def match_resume_to_job(
    resume_text: str,
    job_description: str,
    job_title: str = "Target Role",
    resume_id: str | None = None,
) -> JobMatchResponse:
    _, resume_skills = extract_skills(resume_text)
    _, jd_skills = extract_skills(job_description)

    resume_skill_set = {s.lower() for s in resume_skills}
    jd_skill_set = {s.lower() for s in jd_skills}

    matched_skills = [s for s in jd_skills if s.lower() in resume_skill_set]
    missing_skills = [s for s in jd_skills if s.lower() not in resume_skill_set]
    bonus_skills = [s for s in resume_skills if s.lower() not in jd_skill_set]

    jd_keywords = _extract_top_keywords(job_description, limit=18)
    resume_tokens = set(_tokenize(resume_text))
    matched_keywords = [kw for kw in jd_keywords if kw in resume_tokens]
    missing_keywords = [kw for kw in jd_keywords if kw not in resume_tokens]

    # Sub-scores (0-100)
    if jd_skills:
        skill_match_pct = round((len(matched_skills) / len(jd_skills)) * 100)
    else:
        skill_match_pct = round(
            (len(matched_keywords) / max(1, len(jd_keywords))) * 100
        )

    cosine_sim = _tfidf_cosine_similarity(resume_text, job_description)
    # Calibrate cosine similarity (raw TF-IDF on short vs long docs usually sits 0.15-0.75)
    text_similarity_pct = min(100, round(cosine_sim * 145))

    keyword_coverage_pct = round(
        (len(matched_keywords) / max(1, len(jd_keywords))) * 100
    )

    overall_score = min(
        100,
        round(
            skill_match_pct * 0.55
            + text_similarity_pct * 0.25
            + keyword_coverage_pct * 0.20
        ),
    )

    recommendations: List[str] = []
    if missing_skills:
        top_missing = ", ".join(missing_skills[:5])
        recommendations.append(
            f"Close key skill gaps if you have experience with them: highlight {top_missing} in your Skills or Projects sections."
        )
    else:
        recommendations.append(
            "You cover all detected technical skills in this job description — focus on quantifying impact in your top 2 projects."
        )

    if missing_keywords:
        recommendations.append(
            f"Mirror the job description terminology naturally (e.g., {', '.join(missing_keywords[:5])}) to pass ATS keyword filters."
        )

    if bonus_skills:
        recommendations.append(
            f"Leverage your bonus strengths ({', '.join(bonus_skills[:4])}) as differentiators in your summary or interview."
        )

    if overall_score < 60:
        recommendations.append(
            "Tailor your Professional Summary to explicitly reflect the target role and align your top 3 bullets to the JD requirements."
        )

    tailored_bullet_tips: List[str] = []
    if missing_skills:
        s1 = missing_skills[0]
        tailored_bullet_tips.append(
            f"Example bullet (if applicable): 'Designed and deployed a service integrating {s1}, improving workflow reliability and reducing manual effort by X%.'"
        )
    if matched_skills:
        top_matched = ", ".join(matched_skills[:3])
        tailored_bullet_tips.append(
            f"Highlight your matched stack ({top_matched}) near the top of your Experience/Projects with concrete metrics (latency, accuracy, users)."
        )
    if not tailored_bullet_tips:
        tailored_bullet_tips.append(
            "Lead every bullet with a strong action verb + technology used + measurable outcome."
        )

    return JobMatchResponse(
        resume_id=resume_id,
        job_title=(job_title or "Target Role").strip(),
        match_score=overall_score,
        fit_verdict=_verdict(overall_score),
        skill_match_score=skill_match_pct,
        text_similarity_score=text_similarity_pct,
        keyword_coverage_score=keyword_coverage_pct,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        bonus_skills=bonus_skills[:12],
        matched_keywords=matched_keywords[:12],
        missing_keywords=missing_keywords[:12],
        recommendations=recommendations,
        tailored_bullet_tips=tailored_bullet_tips,
    )
