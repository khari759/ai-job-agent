
import json
from math import inf

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
)
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.models.job import Job
from app.models.job_match import JobMatch
from app.schemas.job import (
    JobCreate,
    JobUpdate,
    JobResponse,
    JobRecommendationItem,
    JobRecommendationResponse,
)
from app.services.job_discovery_service import is_target_location


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


EXCLUDED_JOB_STATUSES = {
    "closed",
    "expired",
    "inactive",
    "filled",
}


# HELPER: PARSE MATCHED AND MISSING SKILLS
def parse_skills(value) -> list[str]:
    if not value:
        return []

    if isinstance(value, list):
        return [str(skill) for skill in value]

    try:
        parsed = json.loads(value)

        if isinstance(parsed, list):
            return [str(skill) for skill in parsed]

    except (json.JSONDecodeError, TypeError):
        pass

    return [
        skill.strip()
        for skill in str(value).split(",")
        if skill.strip()
    ]


# HELPER: MATCH CATEGORY
def get_match_category(match_percentage: float) -> str:
    if match_percentage >= 80:
        return "Strong"

    if match_percentage >= 65:
        return "Good"

    if match_percentage >= 50:
        return "Moderate"

    return "Low"


# HELPER: LOCATION TYPE
def get_location_type(location: str) -> str:
    normalized = (location or "").lower()

    if "hyderabad" in normalized:
        return "hyderabad"

    return "remote"


# HELPER: RANKING
def get_ranking_key(item):
    job, match = item

    experience_gap = (
        match.experience_gap
        if match.experience_gap is not None
        else inf
    )

    location_priority = (
        0
        if "hyderabad" in (job.location or "").lower()
        else 1
    )

    created_timestamp = (
        job.created_at.timestamp()
        if job.created_at
        else 0
    )

    return (
        -match.match_percentage,
        experience_gap,
        location_priority,
        -created_timestamp,
    )


# CREATE JOB
@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
):
    job = Job(
        **payload.model_dump(mode="json")
    )

    try:
        db.add(job)
        db.commit()
        db.refresh(job)

        return job

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Job already exists",
        )


# GET ALL JOBS
@router.get(
    "/",
    response_model=list[JobResponse],
)
def get_jobs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    location: str | None = None,
    search: str | None = None,
):
    query = db.query(Job)

    if location:
        query = query.filter(
            Job.location.ilike(f"%{location}%")
        )

    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%")
        )

    return (
        query
        .order_by(Job.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# GET RECOMMENDED JOBS
@router.get(
    "/recommended",
    response_model=JobRecommendationResponse,
)
def get_recommended_jobs(
    user_id: int = Query(..., gt=0),
    resume_id: int = Query(..., gt=0),
    min_match: float = Query(65, ge=0, le=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Return ranked jobs using existing JobMatch records.

    Location preference:
    Hyderabad + India-eligible remote.

    Excluded statuses:
    closed, expired, inactive, filled.
    """

    results = (
        db.query(Job, JobMatch)
        .join(
            JobMatch,
            JobMatch.job_id == Job.id,
        )
        .filter(
            JobMatch.user_id == user_id,
            JobMatch.resume_id == resume_id,
            JobMatch.match_percentage >= min_match,
        )
        .all()
    )

    eligible_results = []

    for job, match in results:

        # Exclude unavailable jobs.
        job_status = (
            (job.status or "").strip().lower()
        )

        if job_status in EXCLUDED_JOB_STATUSES:
            continue

        # Apply Hyderabad + India-eligible remote preference.
        if not is_target_location(
            job.location or "",
            job.description or "",
        ):
            continue

        eligible_results.append((job, match))

    # Rank eligible jobs.
    eligible_results.sort(
        key=get_ranking_key
    )

    total = len(eligible_results)

    # Paginate after filtering and ranking.
    paginated_results = eligible_results[
        skip:skip + limit
    ]

    items = []

    for position, (job, match) in enumerate(
        paginated_results,
        start=skip + 1,
    ):
        items.append(
            JobRecommendationItem(
                ranking_position=position,

                # Job information
                job_id=job.id,
                title=job.title,
                company=job.company,
                location=job.location,
                source=job.source,
                job_url=job.job_url,
                description=job.description,
                experience=job.experience,
                salary=job.salary,
                status=job.status,
                job_created_at=job.created_at,

                # Matching information
                match_id=match.id,
                match_percentage=match.match_percentage,
                match_category=get_match_category(
                    match.match_percentage
                ),

                matched_skills=parse_skills(
                    match.matched_skills
                ),
                missing_skills=parse_skills(
                    match.missing_skills
                ),

                required_experience=match.required_experience,
                candidate_experience=match.candidate_experience,
                experience_gap=match.experience_gap,

                score_breakdown=match.score_breakdown,
                recommendation=match.recommendation,

                location_type=get_location_type(
                    job.location or ""
                ),
            )
        )

    return JobRecommendationResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=items,
    )


# GET JOB BY ID
@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    return job


# UPDATE JOB
@router.patch(
    "/{job_id}",
    response_model=JobResponse,
)
def update_job(
    job_id: int,
    payload: JobUpdate,
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    update_data = payload.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(job, key, value)

    try:
        db.commit()
        db.refresh(job)

        return job

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update job",
        )


# DELETE JOB
@router.delete("/{job_id}")
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    db.delete(job)
    db.commit()

    return {
        "message": "Job deleted successfully"
    }
