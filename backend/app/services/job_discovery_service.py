
import logging
import re
from html import unescape

import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from app.models.job import Job

logger = logging.getLogger(__name__)

BASE_URL = "https://boards-api.greenhouse.io/v1/boards"


def clean_html(value: str | None) -> str:
    if not value:
        return ""

    decoded = unescape(value)
    return BeautifulSoup(decoded, "html.parser").get_text(
        separator=" ",
        strip=True,
    )


TARGET_ROLE_KEYWORDS = [
    "python developer",
    "python engineer",
    "django developer",
    "django engineer",
    "fastapi developer",
    "react developer",
    "react engineer",
    "frontend developer",
    "front-end developer",
    "next.js developer",
    "full stack developer",
    "full-stack developer",
    "fullstack developer",
    "software engineer - python",
    "software engineer, python",
    "frontend engineer",
    "front-end engineer",
    "front end engineer",
    "python software engineer",
    "software engineer (python)",
    "python backend engineer",
    "backend engineer (python)",
]


GLOBAL_REMOTE_KEYWORDS = [
    "remote worldwide",
    "remote - worldwide",
    "remote, worldwide",
    "remote anywhere",
    "work from anywhere",
    "globally remote",
]


INDIA_ELIGIBILITY_KEYWORDS = [
    "india eligible",
    "eligible to work from india",
    "must be based in india",
    "based in india",
    "located in india",
    "remote within india",
    "remote in india",
    "india only",
    "india-based candidates",
    "candidates in india",
    "working from india",
]


def is_target_role(title: str, description: str = "") -> bool:
    normalized_title = (title or "").lower().strip()

    return any(
        keyword in normalized_title
        for keyword in TARGET_ROLE_KEYWORDS
    )




def is_target_location(
    location: str,
    description: str = "",
) -> bool:
    normalized_description = (description or "").lower()

    if not location:
        return False

    location_entries = re.split(r"[;\n|]+", location.lower())

    for entry in location_entries:
        normalized_location = entry.strip()

        if not normalized_location:
            continue

        # Hyderabad jobs.
        if "hyderabad" in normalized_location:
            return True

        # Remote explicitly restricted to India.
        if (
            "remote" in normalized_location
            and "india" in normalized_location
        ):
            return True

        is_global_remote = any(
            phrase in normalized_location
            for phrase in GLOBAL_REMOTE_KEYWORDS
        )

        is_remote = "remote" in normalized_location

        if not is_remote:
            continue

        # An explicit non-India remote region takes precedence
        # over generic India eligibility in the description.
        scope_match = re.search(
            r"\bremote\s*(?:,|;|-|\(|\[)\s*([^,;)\]]+)",
            normalized_location,
        )

        if scope_match and not is_global_remote:
            remote_scope = scope_match.group(1).strip()

            if "india" not in remote_scope:
                continue

        # Generic/global remote requires India eligibility.
        india_eligible = any(
            phrase in normalized_description
            for phrase in INDIA_ELIGIBILITY_KEYWORDS
        )

        if india_eligible:
            return True

    return False



def validate_board_token(token: str) -> str:
    token = token.strip().lower()

    if not re.fullmatch(r"[a-z0-9_-]{1,100}", token):
        raise ValueError("Invalid Greenhouse board token")

    return token


async def discover_greenhouse_jobs(
    db: Session,
    board_token: str,
) -> dict:
    token = validate_board_token(board_token)

    async with httpx.AsyncClient(timeout=30.0) as client:
        board_response = await client.get(
            f"{BASE_URL}/{token}"
        )
        board_response.raise_for_status()
        board_data = board_response.json()

        jobs_response = await client.get(
            f"{BASE_URL}/{token}/jobs",
            params={"content": "true"},
        )
        jobs_response.raise_for_status()
        jobs_data = jobs_response.json()

    company_name = board_data.get("name") or token.title()
    jobs = jobs_data.get("jobs", [])

    inserted = 0
    updated = 0
    skipped = 0

    for item in jobs:
        source_job_id = str(item.get("id") or "").strip()
        title = (item.get("title") or "").strip()
        job_url = (item.get("absolute_url") or "").strip()

        location_data = item.get("location") or {}
        location = location_data.get("name") or ""

        if not source_job_id or not title or not job_url:
            skipped += 1
            continue

        description = clean_html(item.get("content"))

        # Filter by target job roles.
        if not is_target_role(title):
            skipped += 1
            continue

        # Filter by Hyderabad + India-eligible remote preference.
        if not is_target_location(location, description):
            skipped += 1
            continue

        existing = (
            db.query(Job)
            .filter(
                Job.source == "greenhouse",
                Job.source_job_id == source_job_id,
            )
            .first()
        )

        if existing:
            existing.title = title
            existing.company = company_name
            existing.location = location
            existing.job_url = job_url
            existing.description = description
            updated += 1
            continue

        # Protect against a duplicate URL already stored from another source.
        existing_url = (
            db.query(Job)
            .filter(Job.job_url == job_url)
            .first()
        )

        if existing_url:
            skipped += 1
            continue

        db.add(
            Job(
                title=title,
                company=company_name,
                location=location,
                source="greenhouse",
                source_job_id=source_job_id,
                job_url=job_url,
                description=description,
                status="discovered",
            )
        )
        inserted += 1

    db.commit()

    return {
        "board_token": token,
        "fetched": len(jobs),
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
    }
