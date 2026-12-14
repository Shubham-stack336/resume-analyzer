from __future__ import annotations

from typing import List

from app.data.skills_db import ROLE_PROFILES
from app.schemas import (
    ATSAnalysis,
    ImprovementTip,
    ParsedResume,
    RoleSuggestion,
    ScoreBreakdown,
)


def _compute_grade(score: int) -> tuple[str, str]:
    if score >= 88:
        return "A+", "ATS Ready (Top Tier)"
    if score >= 75:
        return "A", "Strong Resume"
    if score >= 60:
        return "B", "Good — Needs Minor Polish"
    if score >= 45:
        return "C", "Fair — Needs Optimization"
    return "D", "Weak — Needs Major Revision"


def _suggest_roles(skills: List[str]) -> List[RoleSuggestion]:
    skill_set = {s.lower() for s in skills}
    suggestions: List[RoleSuggestion] = []
    for role, target_skills in ROLE_PROFILES.items():
        matched = [s for s in target_skills if s.lower() in skill_set]
        if not matched:
            continue
        confidence = min(100, round((len(matched) / max(1, len(target_skills) * 0.65)) * 100))
        suggestions.append(
            RoleSuggestion(role=role, confidence=confidence, matched_skills=matched)
        )
    suggestions.sort(key=lambda r: (r.confidence, len(r.matched_skills)), reverse=True)
    return suggestions[:3]


def analyze_resume(parsed: ParsedResume, pages: int = 1) -> ATSAnalysis:
    strengths: List[str] = []
    improvements: List[ImprovementTip] = []

    # 1. Contact Completeness (max 15)
    contact_pts = 0
    if parsed.contact.email:
        contact_pts += 5
    else:
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Contact",
                message="Add a professional email address so recruiters and ATS systems can reach you.",
            )
        )
    if parsed.contact.phone:
        contact_pts += 4
    else:
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Contact",
                message="Include a phone number in your header.",
            )
        )
    if parsed.contact.linkedin:
        contact_pts += 3
    else:
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Links",
                message="Add your LinkedIn profile URL to boost recruiter trust.",
            )
        )
    if parsed.contact.github or parsed.contact.portfolio_links:
        contact_pts += 3
    else:
        improvements.append(
            ImprovementTip(
                priority="low",
                category="Links",
                message="Include a GitHub or portfolio link to showcase real projects.",
            )
        )

    if contact_pts >= 12:
        strengths.append("Complete contact header with email, phone, and professional links.")

    # 2. Section Structure (max 20)
    core_present = 5 - len(parsed.missing_sections)
    section_pts = min(20, core_present * 4)
    if "Projects" in parsed.sections_found or "Experience" in parsed.sections_found:
        if parsed.missing_sections:
            improvements.append(
                ImprovementTip(
                    priority="medium",
                    category="Structure",
                    message=f"Consider adding missing core section(s): {', '.join(parsed.missing_sections)}.",
                )
            )
    else:
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Structure",
                message="Add an Experience or Projects section — recruiters look for applied hands-on work first.",
            )
        )
    if len(parsed.sections_found) >= 5:
        strengths.append(f"Well-structured layout with {len(parsed.sections_found)} recognizable ATS sections.")

    # 3. Skills Coverage (max 20)
    skill_count = len(parsed.all_skills)
    if skill_count >= 14:
        skills_pts = 20
        strengths.append(f"Strong technical skill breadth ({skill_count} verified skills detected across {len(parsed.skills_by_category)} categories).")
    elif skill_count >= 9:
        skills_pts = 16
        strengths.append(f"Good skill coverage ({skill_count} skills identified).")
    elif skill_count >= 5:
        skills_pts = 11
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Skills",
                message="Expand your Technical Skills section with relevant frameworks, databases, and tools you have used.",
            )
        )
    else:
        skills_pts = max(2, skill_count * 2)
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Skills",
                message="Very few technical or domain skills detected. Add a clear, comma-separated Skills section.",
            )
        )

    # 4. Quantified Impact & Metrics (max 15)
    metric_count = len(parsed.metrics_found)
    if metric_count >= 4:
        impact_pts = 15
        strengths.append(f"Impact-driven bullets with {metric_count} quantified metrics ({', '.join(parsed.metrics_found[:3])}).")
    elif metric_count >= 2:
        impact_pts = 10
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Impact",
                message="Good start with metrics! Add a few more numbers (%, latency reduction, users served, time saved) to project bullets.",
            )
        )
    elif metric_count == 1:
        impact_pts = 6
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Impact",
                message="Only 1 quantified metric found. Quantify outcomes in your bullets (e.g., 'Reduced API latency by 35%').",
            )
        )
    else:
        impact_pts = 2
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Impact",
                message="No measurable metrics detected. Add numbers, percentages, or scale to demonstrate impact.",
            )
        )

    # 5. Action Verbs & Bullet Quality (max 15)
    verb_count = len(parsed.action_verbs_found)
    if verb_count >= 8:
        verbs_pts = 15
        strengths.append(f"Strong action-oriented phrasing using {verb_count} impact verbs (e.g., {', '.join(parsed.action_verbs_found[:4])}).")
    elif verb_count >= 4:
        verbs_pts = 11
    elif verb_count >= 1:
        verbs_pts = 6
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Writing",
                message="Start bullet points with strong action verbs like 'Engineered', 'Architected', 'Optimized', or 'Automated'.",
            )
        )
    else:
        verbs_pts = 2
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Writing",
                message="Replace passive descriptions with bullet points starting with strong action verbs.",
            )
        )

    # 6. Length & Formatting (max 15)
    wc = parsed.word_count
    if 220 <= wc <= 850 and pages <= 2:
        length_pts = 15
        strengths.append(f"Optimal resume length ({wc} words across {pages} page{'s' if pages > 1 else ''}).")
    elif 140 <= wc < 220:
        length_pts = 10
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Length",
                message=f"Resume is a bit brief ({wc} words). Aim for 250–650 words with detailed project/experience bullets.",
            )
        )
    elif 850 < wc <= 1200:
        length_pts = 11
        improvements.append(
            ImprovementTip(
                priority="low",
                category="Length",
                message=f"Resume is slightly dense ({wc} words). Keep bullets concise for quick 6-second recruiter scans.",
            )
        )
    elif wc < 140:
        length_pts = 5
        improvements.append(
            ImprovementTip(
                priority="high",
                category="Length",
                message=f"Resume is too sparse ({wc} words). Add project descriptions, achievements, and skills.",
            )
        )
    else:
        length_pts = 8
        improvements.append(
            ImprovementTip(
                priority="medium",
                category="Length",
                message=f"Resume is lengthy ({wc} words, {pages} pages). Trim older or redundant details to 1–2 pages.",
            )
        )

    total_score = min(
        100,
        contact_pts + section_pts + skills_pts + impact_pts + verbs_pts + length_pts,
    )
    grade, readiness_label = _compute_grade(total_score)

    priority_order = {"high": 0, "medium": 1, "low": 2}
    improvements.sort(key=lambda tip: priority_order.get(tip.priority, 3))

    return ATSAnalysis(
        ats_score=total_score,
        grade=grade,
        readiness_label=readiness_label,
        breakdown=ScoreBreakdown(
            contact_completeness=contact_pts,
            section_structure=section_pts,
            skills_coverage=skills_pts,
            quantified_impact=impact_pts,
            action_verbs_quality=verbs_pts,
            length_and_formatting=length_pts,
        ),
        strengths=strengths,
        improvements=improvements,
        suggested_roles=_suggest_roles(parsed.all_skills),
    )
