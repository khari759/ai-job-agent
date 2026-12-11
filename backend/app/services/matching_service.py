
import re


SKILL_ALIASES = {
    "Python": ["python"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "React": ["react", "react.js"],
    "Next.js": ["next.js", "nextjs"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "Node.js": ["node.js", "nodejs"],
    "PHP": ["php"],
    "Laravel": ["laravel"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "Redis": ["redis"],
    "Celery": ["celery"],
    "Docker": ["docker"],
    "AWS": ["aws", "amazon web services"],
    "Git": ["git"],
    "REST API": ["rest api", "restful api", "rest apis"],
    "Redux": ["redux"],
    "HTML": ["html"],
    "CSS": ["css"],
    "Tailwind CSS": ["tailwind", "tailwind css"],
    "Material UI": ["material ui", "mui"],

    # Specialized technologies
    "Chrome Extensions": ["chrome extension", "chrome extensions"],
    "WebSockets": ["websocket", "websockets", "web socket"],
    "Playwright": ["playwright"],
    "Manifest V3": ["manifest v3"],
    "Module Federation": ["module federation"],
    "WebGL": ["webgl"],
    "SVG": ["svg"],
    "CSP": ["content security policy"],
    "Accessibility": ["accessibility", "wcag"],
    "Browser DevTools": ["devtools", "developer tools"],
}

SPECIALIZED_SKILLS = {
    "Chrome Extensions",
    "WebSockets",
    "Playwright",
    "Manifest V3",
    "Module Federation",
    "WebGL",
    "SVG",
    "CSP",
    "Accessibility",
    "Browser DevTools",
}


def contains_term(text: str, term: str) -> bool:
    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(term.lower())
        + r"(?![a-z0-9])"
    )
    return bool(re.search(pattern, text.lower()))


def extract_skills(text: str) -> list[str]:
    if not text:
        return []

    found_skills = []

    for skill, aliases in SKILL_ALIASES.items():
        if any(contains_term(text, alias) for alias in aliases):
            found_skills.append(skill)

    return found_skills


def extract_required_experience(text: str):
    """
    Extract minimum experience such as:
    7+ years, 5 years, 3 yrs.
    """
    matches = re.findall(
        r"\b(\d{1,2})\s*\+?\s*(?:years?|yrs?)\b",
        text.lower(),
    )

    if not matches:
        return None

    return max(int(value) for value in matches)


def calculate_role_alignment(
    job_title: str,
    resume_content: str,
) -> float:

    title = job_title.lower()

    if any(term in title for term in ["frontend", "front-end", "front end"]):
        signals = ["react", "javascript", "typescript", "html", "css"]

    elif any(term in title for term in ["backend", "back-end", "back end"]):
        signals = ["python", "django", "fastapi", "node.js", "php", "laravel"]

    elif any(term in title for term in ["fullstack", "full-stack", "full stack"]):
        signals = ["react", "javascript", "python", "django", "fastapi", "node.js"]

    else:
        return 5.0

    matched = sum(
        1 for signal in signals
        if contains_term(resume_content, signal)
    )

    return round((matched / len(signals)) * 10, 2)


def calculate_match(
    resume_skills: list,
    job_description: str,
    resume_text: str = "",
    experience_years: int = 0,
    job_title: str = "",
):
    required_skills = extract_skills(job_description)

    resume_content = " ".join([
        *(str(skill) for skill in (resume_skills or [])),
        resume_text or "",
    ]).lower()

    matched_skills = [
        skill for skill in required_skills
        if any(
            contains_term(resume_content, alias)
            for alias in SKILL_ALIASES[skill]
        )
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in matched_skills
    ]

    core_required = [
        skill for skill in required_skills
        if skill not in SPECIALIZED_SKILLS
    ]

    specialized_required = [
        skill for skill in required_skills
        if skill in SPECIALIZED_SKILLS
    ]

    core_matched = [
        skill for skill in core_required
        if skill in matched_skills
    ]

    specialized_matched = [
        skill for skill in specialized_required
        if skill in matched_skills
    ]

    # 1. Core technical skills: 40%
    skill_score = (
        40 * len(core_matched) / len(core_required)
        if core_required else 40
    )

    # 2. Relevant experience: 30%
    required_experience = extract_required_experience(
        job_description
    )

    candidate_experience = max(0, experience_years or 0)

    if required_experience:
        experience_score = min(
            candidate_experience / required_experience,
            1.0,
        ) * 30
    else:
        experience_score = 30

    # 3. Specialized technologies: 20%
    specialized_score = (
        20 * len(specialized_matched) / len(specialized_required)
        if specialized_required else 20
    )

    # 4. Role alignment: 10%
    role_score = calculate_role_alignment(
        job_title,
        resume_content,
    )

    total_score = round(
        skill_score
        + experience_score
        + specialized_score
        + role_score,
        2,
    )

    experience_gap = (
        max(required_experience - candidate_experience, 0)
        if required_experience else 0
    )

    return {
        "match_percentage": total_score,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "required_experience": required_experience,
        "candidate_experience": candidate_experience,
        "experience_gap": experience_gap,
        "score_breakdown": {
            "technical_skills": round(skill_score, 2),
            "experience": round(experience_score, 2),
            "specialized_technologies": round(specialized_score, 2),
            "role_alignment": round(role_score, 2),
        },
    }
