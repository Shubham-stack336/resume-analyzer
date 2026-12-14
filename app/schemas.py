from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio_links: List[str] = Field(default_factory=list)


class ParsedResume(BaseModel):
    candidate_name: Optional[str] = None
    contact: ContactInfo = Field(default_factory=ContactInfo)
    sections_found: List[str] = Field(default_factory=list)
    missing_sections: List[str] = Field(default_factory=list)
    skills_by_category: Dict[str, List[str]] = Field(default_factory=dict)
    all_skills: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    estimated_experience_years: float = 0.0
    experience_level: str = "Entry-Level / Fresher"
    action_verbs_found: List[str] = Field(default_factory=list)
    metrics_found: List[str] = Field(default_factory=list)
    word_count: int = 0
    line_count: int = 0
    bullet_count: int = 0


class ScoreBreakdown(BaseModel):
    contact_completeness: int
    section_structure: int
    skills_coverage: int
    quantified_impact: int
    action_verbs_quality: int
    length_and_formatting: int


class ImprovementTip(BaseModel):
    priority: str  # "high" | "medium" | "low"
    category: str
    message: str


class RoleSuggestion(BaseModel):
    role: str
    confidence: int
    matched_skills: List[str] = Field(default_factory=list)


class ATSAnalysis(BaseModel):
    ats_score: int
    grade: str
    readiness_label: str
    breakdown: ScoreBreakdown
    strengths: List[str] = Field(default_factory=list)
    improvements: List[ImprovementTip] = Field(default_factory=list)
    suggested_roles: List[RoleSuggestion] = Field(default_factory=list)


class ResumeUploadResponse(BaseModel):
    resume_id: str
    filename: Optional[str] = None
    pages: int
    candidate_name: Optional[str] = None
    ats_score: int
    grade: str
    skills_count: int
    message: str


class ResumeTextResponse(BaseModel):
    resume_id: str
    pages: int
    text: str


class FullResumeAnalysisResponse(BaseModel):
    resume_id: str
    filename: Optional[str] = None
    pages: int
    parsed: ParsedResume
    analysis: ATSAnalysis
    raw_text_preview: str


class JobMatchRequest(BaseModel):
    resume_id: Optional[str] = None
    resume_text: Optional[str] = None
    job_title: Optional[str] = Field(default="Target Role", max_length=150)
    job_description: str = Field(..., min_length=20)


class JobMatchResponse(BaseModel):
    match_id: Optional[str] = None
    resume_id: Optional[str] = None
    job_title: str
    match_score: int
    fit_verdict: str
    skill_match_score: int
    text_similarity_score: int
    keyword_coverage_score: int
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    bonus_skills: List[str] = Field(default_factory=list)
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    tailored_bullet_tips: List[str] = Field(default_factory=list)


class ResumeSummaryItem(BaseModel):
    resume_id: str
    filename: Optional[str] = None
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    pages: int
    word_count: int
    ats_score: int
    created_at: str


class MatchHistoryItem(BaseModel):
    match_id: str
    resume_id: str
    job_title: str
    match_score: int
    fit_verdict: str
    created_at: str
