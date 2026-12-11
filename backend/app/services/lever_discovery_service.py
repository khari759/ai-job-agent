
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

logger = logging.getLogger(__name__)

LEVER_API_HOSTS = [
    "https://api.lever.co/v0/postings",
    "https://api.eu.lever.co/v0/postings",
]


def validate_site(site: str) -> str:
    site = site.strip().lower()

    if not re.fullmatch(r"[a-z0-9_-]{1,100}", site):
        raise ValueError("Invalid Lever site identifier")

    return site


async def discover_lever_jobs(
    db: Session,
    site: str,
    company_name: str | None = None,
) -> dict:
    site = validate_site(site)

    postings = None
    last_error = None

    async with httpx.AsyncClient(timeout=30.0) as client:
        for host in LEVER_API_HOSTS:
            try:
                response = await client.get(
                    f"{host}/{site}",
                    params={"mode": "json"},
                )
                response.raise_for_status()

                data = response.json()

                if not isinstance(data, list):
                    raise ValueError(
                        "Unexpected Lever API response"
                    )

                postings = data
                break

            except httpx.HTTPStatusError as exc:
                last_error = exc

                if exc.response.status_code != 404:
                    raise

    if postings is None:
        raise last_error or ValueError(
            "Lever board unavailable"
        )

    company = (
        company_name
        or site.replace("-", " ").title()
    )

    inserted = 0
    updated = 0
    skipped = 0

    for item in postings:
        raw_id = str(item.get("id") or "").strip()

        source_job_id = (
            f"{site}:{raw_id}" if raw_id else ""
        )

        title = (item.get("text") or "").strip()

        job_url = (
            item.get("hostedUrl")
            or item.get("applyUrl")
            or ""
        ).strip()

        categories = item.get("categories") or {}

        location = (
            categories.get("location") or ""
        ).strip()

        description = (
            item.get("descriptionPlain")
            or clean_html(item.get("description"))
        )

        if not source_job_id or not title or not job_url:
            skipped += 1
            continue

        if not is_target_role(title):
            skipped += 1
            continue

        if not is_target_location(location):
            skipped += 1
            continue

        existing = (
            db.query(Job)
            .filter(
                Job.source == "lever",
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
                source="lever",
                source_job_id=source_job_id,
                job_url=job_url,
                description=description,
                status="discovered",
            )
        )

        inserted += 1

    db.commit()

    return {
        "site": site,
        "fetched": len(postings),
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
        "message": (
            "No published jobs available on this board"
            if not postings
            else "Discovery completed successfully"
        ),
    }
