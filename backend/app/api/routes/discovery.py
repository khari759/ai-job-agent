
import logging

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.discovery import UnifiedDiscoveryRequest

from app.core.database import get_db
from app.schemas.discovery import GreenhouseDiscoveryRequest
from app.services.job_discovery_service import (
    discover_greenhouse_jobs,
)
from app.schemas.lever import LeverDiscoveryRequest
from app.services.lever_discovery_service import discover_lever_jobs
from app.services.ashby_discovery_service import discover_ashby_jobs
from app.schemas.discovery import AshbyDiscoveryRequest

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/discovery",
    tags=["Job Discovery"],
)


@router.post("/greenhouse")
async def discover_greenhouse(
    payload: GreenhouseDiscoveryRequest,
    db: Session = Depends(get_db),
):
    results = []
    failures = []

    for token in payload.board_tokens:
        try:
            result = await discover_greenhouse_jobs(
                db=db,
                board_token=token,
            )
            results.append(result)

        except (httpx.HTTPError, ValueError) as exc:
            db.rollback()
            logger.warning(
                "Greenhouse discovery failed for %s: %s",
                token,
                exc,
            )
            failures.append({
                "board_token": token,
                "error": str(exc),
            })

        except Exception:
            db.rollback()
            logger.exception(
                "Unexpected discovery error for board %s",
                token,
            )
            failures.append({
                "board_token": token,
                "error": "Unexpected discovery error",
            })

    if not results and failures:
        raise HTTPException(
            status_code=502,
            detail={
                "message": "Unable to discover jobs from the requested boards",
                "failures": failures,
            },
        )

    return {
        "message": "Greenhouse discovery completed",
        "results": results,
        "failures": failures,
        "total_inserted": sum(r["inserted"] for r in results),
        "total_updated": sum(r["updated"] for r in results),
    }


@router.post("/lever")
async def discover_lever(
    payload: LeverDiscoveryRequest,
    db: Session = Depends(get_db),
):
    results = []
    failures = []

    for site in payload.sites:
        try:
            result = await discover_lever_jobs(
                db=db,
                site=site,
                company_name=payload.company_names.get(site),
            )
            results.append(result)

        except (httpx.HTTPError, ValueError) as exc:
            db.rollback()
            logger.warning(
                "Lever discovery failed for %s: %s",
                site,
                exc,
            )
            failures.append({
                "site": site,
                "error": str(exc),
            })

        except Exception:
            db.rollback()
            logger.exception(
                "Unexpected Lever discovery error for %s",
                site,
            )
            failures.append({
                "site": site,
                "error": "Unexpected discovery error",
            })

    if not results and failures:
        raise HTTPException(
            status_code=502,
            detail={
                "message": "Unable to discover Lever jobs",
                "failures": failures,
            },
        )

    return {
        "message": "Lever discovery completed",
        "results": results,
        "failures": failures,
        "total_inserted": sum(r["inserted"] for r in results),
        "total_updated": sum(r["updated"] for r in results),
    }

@router.post("/run")
async def run_unified_discovery(
    payload: UnifiedDiscoveryRequest,
    db: Session = Depends(get_db),
):
    if not (
    payload.greenhouse_boards
    or payload.lever_sites
    or payload.ashby_boards
    ):
        raise HTTPException(
            status_code=422,
            detail="Provide at least one Greenhouse board, Lever site, or Ashby board",
        )
    results = []
    failures = []

    # Greenhouse boards
    for token in payload.greenhouse_boards:
        try:
            result = await discover_greenhouse_jobs(
                db=db,
                board_token=token,
            )
            results.append({
                "source": "greenhouse",
                **result,
            })

        except Exception as exc:
            db.rollback()
            logger.exception("Greenhouse discovery failed: %s", token)
            failures.append({
                "source": "greenhouse",
                "board": token,
                "error": str(exc),
            })

    # Lever sites
    for site in payload.lever_sites:
        try:
            result = await discover_lever_jobs(
                db=db,
                site=site,
                company_name=payload.company_names.get(site),
            )
            results.append({
                "source": "lever",
                **result,
            })

        except Exception as exc:
            db.rollback()
            logger.exception("Lever discovery failed: %s", site)
            failures.append({
                "source": "lever",
                "site": site,
                "error": str(exc),
            })
    # Ashby boards
    for board in payload.ashby_boards:
        try:
            result = await discover_ashby_jobs(
                db=db,
                board_name=board,
                company_name=payload.company_names.get(board),
            )
            results.append({
                "source": "ashby",
                **result,
            })

        except Exception as exc:
            db.rollback()
            logger.exception("Ashby discovery failed: %s", board)
            failures.append({
                "source": "ashby",
                "board": board, 
                "error": str(exc),
            })

    return {
        "message": "Unified discovery completed",
        "results": results,
        "failures": failures,
        "total_fetched": sum(r["fetched"] for r in results),
        "total_inserted": sum(r["inserted"] for r in results),
        "total_updated": sum(r["updated"] for r in results),
        "total_skipped": sum(r["skipped"] for r in results),
    }

@router.post("/ashby")
async def discover_ashby(
    payload: AshbyDiscoveryRequest,
    db: Session = Depends(get_db),
):
    results = []
    failures = []

    for board in payload.board_names:
        try:
            result = await discover_ashby_jobs(
                db=db,
                board_name=board,
                company_name=payload.company_names.get(board),
            )
            results.append(result)

        except Exception as exc:
            db.rollback()
            logger.exception("Ashby discovery failed: %s", board)
            failures.append({
                "board": board,
                "error": str(exc),
            })

    return {
        "message": "Ashby discovery completed",
        "results": results,
        "failures": failures,
    }