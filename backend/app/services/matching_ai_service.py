
import logging

from google import genai

from app.core.config import settings

logger = logging.getLogger(__name__)


def generate_recommendation(
    job_title: str,
    company: str,
    match_percentage: float,
    matched_skills: list[str],
    missing_skills: list[str],
    candidate_experience: float = 0,
    required_experience: float = 0,
    experience_gap: float = 0,
    score_breakdown: dict | None = None,
) -> str:

    experience_summary = (
        f"{candidate_experience} years candidate experience "
        f"vs {required_experience} years required experience. "
        f"Experience gap: {experience_gap} years."
    )

    breakdown = score_breakdown or {}

    if not settings.GEMINI_API_KEY:
        return (
            f"Match score: {match_percentage}%. "
            f"{experience_summary} "
            f"Matched skills: {', '.join(matched_skills) or 'None'}. "
            f"Missing skills: {', '.join(missing_skills) or 'None'}. "
            "Review the experience and technical gaps before applying."
        )

    prompt = f"""
You are a technical recruitment assistant.

Analyze this candidate against the job requirements.

JOB DETAILS
Job title: {job_title}
Company: {company}

MATCH ANALYSIS
Match percentage: {match_percentage}%
Candidate experience: {candidate_experience} years
Required experience: {required_experience} years
Experience gap: {experience_gap} years

Matched skills:
{matched_skills}

Missing skills:
{missing_skills}

Score breakdown:
{breakdown}

INSTRUCTIONS
1. Explain the candidate's strongest matching skills.
2. Clearly mention the experience gap, if any.
3. Identify important missing technical skills.
4. Give a realistic application recommendation.
5. Do not invent qualifications, projects, or experience.
6. Do not change or recalculate the provided match percentage.
7. Do not reject the candidate only because of an experience gap.
8. Use professional, concise language in 3-5 sentences.

Return only the recommendation.
"""

    try:
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
        )

        recommendation = (response.text or "").strip()

        if recommendation:
            return recommendation

    except Exception:
        logger.exception("Gemini recommendation generation failed")

    return (
        f"Match score: {match_percentage}%. "
        f"{experience_summary} "
        f"You match {len(matched_skills)} recognized skills "
        f"and are missing {len(missing_skills)}. "
        "Review the missing technical requirements before applying."
    )
