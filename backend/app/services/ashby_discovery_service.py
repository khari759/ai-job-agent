
import logging
import re

import httpx
from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.job_discovery_service import (
    clean_html,
    is_target_role,
    is_target_location,
)
from app.schemas.discovery import AshbyDiscoveryRequest

logger = logging.getLogger(__name__)

ASHBY_BASE_URL = (
    "https://api.ashbyhq.com/posting-api/job-board"
)


def validate_ashby_board(board_name: str) -> str:
    board_name = board_name.strip()

    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", board_name):
        raise ValueError("Invalid Ashby board name")

    return board_name



def build_location(item: dict) -> str:
    locations = []

    primary = item.get("location")
    if primary:
        locations.append(str(primary).strip())

    for secondary in item.get("secondaryLocations") or []:
        if isinstance(secondary, dict):
            location = secondary.get("location")
        else:
            location = secondary

        if location:
            locations.append(str(location).strip())

    address = item.get("address") or {}
    postal_address = address.get("postalAddress") or {}
    country = postal_address.get("addressCountry") or ""

    workplace_type = (item.get("workplaceType") or "").lower()

    # Explicit India eligibility for remote positions.
    if workplace_type == "remote" and country.lower() in (
        "india", "in"
    ):
        locations.append("Remote, India")

    return "; ".join(dict.fromkeys(filter(None, locations)))



async def discover_ashby_jobs(
    db: Session,
    board_name: str,
    company_name: str | None = None,
) -> dict:

    board = validate_ashby_board(board_name)

    url = f"{ASHBY_BASE_URL}/{board}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

    jobs = data.get("jobs", [])
    company = company_name or board.replace("-", " ").title()

    inserted = 0
    updated = 0
    skipped = 0

    for item in jobs:
        source_job_id = str(item.get("id") or "").strip()
        title = (item.get("title") or "").strip()
        job_url = (item.get("jobUrl") or "").strip()

        if not source_job_id or not title or not job_url:
            skipped += 1
            continue

        if not item.get("isListed", True):
            skipped += 1
            continue

        location = build_location(item)

        description = (
            item.get("descriptionPlain")
            or clean_html(item.get("descriptionHtml"))
        )

        if not is_target_role(title):
            skipped += 1
            continue

        if not is_target_location(location):
            skipped += 1
            continue

        existing = (
            db.query(Job)
            .filter(
                Job.source == "ashby",
                Job.source_job_id == source_job_id,
            )
            .first()
        )

        if existing:
            existing.title = title
            existing.company = company
            existing.location = location
            existing.job_url = job_url
            existing.description = description
            updated += 1
            continue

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
                company=company,
                location=location,
                source="ashby",
                source_job_id=source_job_id,
                job_url=job_url,
                description=description,
                status="discovered",
            )
        )

        inserted += 1

    db.commit()

    return {
        "board_name": board,
        "fetched": len(jobs),
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
    }
