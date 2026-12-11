
import asyncio
import json
import logging

from app.core.celery_app import celery_app
from app.core.config import settings
from app.core.database import SessionLocal

from app.services.job_discovery_service import (
    discover_greenhouse_jobs,
)
from app.services.lever_discovery_service import (
    discover_lever_jobs,
)
from app.services.ashby_discovery_service import (
    discover_ashby_jobs,
)

logger = logging.getLogger(__name__)


def parse_boards(value: str) -> list[str]:
    return [
        item.strip()
        for item in value.split(",")
        if item.strip()
    ]


async def execute_discovery():
    db = SessionLocal()

    results = []
    failures = []

    greenhouse_boards = parse_boards(
        settings.GREENHOUSE_BOARDS
    )
    lever_sites = parse_boards(settings.LEVER_SITES)
    ashby_boards = parse_boards(settings.ASHBY_BOARDS)

    try:
        company_names = json.loads(
            settings.COMPANY_NAMES_JSON
        )

        if not isinstance(company_names, dict):
            raise ValueError(
                "COMPANY_NAMES_JSON must contain a JSON object"
            )

        # Greenhouse
        for board in greenhouse_boards:
            try:
                result = await discover_greenhouse_jobs(
                    db=db,
                    board_token=board,
                )
                results.append({
                    "source": "greenhouse",
                    **result,
                })
            except Exception as exc:
                db.rollback()
                logger.exception(
                    "Greenhouse discovery failed: %s", board
                )
                failures.append({
                    "source": "greenhouse",
                    "board": board,
                    "error": str(exc),
                })

        # Lever
        for site in lever_sites:
            try:
                result = await discover_lever_jobs(
                    db=db,
                    site=site,
                    company_name=company_names.get(site),
                )
                results.append({
                    "source": "lever",
                    **result,
                })
            except Exception as exc:
                db.rollback()
                logger.exception(
                    "Lever discovery failed: %s", site
                )
                failures.append({
                    "source": "lever",
                    "site": site,
                    "error": str(exc),
                })

        # Ashby
        for board in ashby_boards:
            try:
                result = await discover_ashby_jobs(
                    db=db,
                    board_name=board,
                    company_name=company_names.get(board),
                )
                results.append({
                    "source": "ashby",
                    **result,
                })
            except Exception as exc:
                db.rollback()
                logger.exception(
                    "Ashby discovery failed: %s", board
                )
                failures.append({
                    "source": "ashby",
                    "board": board,
                    "error": str(exc),
                })

        return {
            "message": "Scheduled discovery completed",
            "results": results,
            "failures": failures,
            "total_fetched": sum(
                item["fetched"] for item in results
            ),
            "total_inserted": sum(
                item["inserted"] for item in results
            ),
            "total_updated": sum(
                item["updated"] for item in results
            ),
            "total_skipped": sum(
                item["skipped"] for item in results
            ),
        }

    finally:
        db.close()


@celery_app.task(
    name="app.tasks.discovery_tasks.run_scheduled_discovery"
)
def run_scheduled_discovery():
    return asyncio.run(execute_discovery())
