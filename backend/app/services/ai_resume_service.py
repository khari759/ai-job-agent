
import json

from google import genai
from google.genai import types

from app.core.config import settings


client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


def analyze_resume(resume_text: str):

    prompt = f"""
    You are an expert technical recruiter.

    Analyze the following resume.

    Extract:

    1. Technical skills
    2. Programming languages
    3. Frontend technologies
    4. Backend technologies
    5. Databases
    6. Tools and platforms
    7. Total professional experience
    8. Professional summary

    Return JSON in this structure:

    {{
        "skills": [],
        "programming_languages": [],
        "frontend": [],
        "backend": [],
        "databases": [],
        "tools": [],
        "total_experience": "",
        "experience_summary": ""
    }}

    Important:
    - Never invent skills.
    - Do not confuse projects with employment.
    - Extract only information present in the resume.
    - If experience is unclear, say it is not specified.

    RESUME:
    {resume_text}
    """

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    result = json.loads(response.text)

    required_fields = [
        "skills",
        "programming_languages",
        "frontend",
        "backend",
        "databases",
        "tools",
        "total_experience",
        "experience_summary",
    ]

    if not isinstance(result, dict):
        raise ValueError("Invalid AI response")

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Missing AI response field: {field}"
            )

    return result
