
import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User
from app.models.job_match import JobMatch

from app.schemas.job_match import (
    MatchAnalyzeRequest,
    MatchResponse,
    MatchAllRequest,
)

from app.services.matching_service import calculate_match
from app.services.matching_ai_service import generate_recommendation
from app.services.job_discovery_service import (
    is_target_role,
    is_target_location,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/matches",
    tags=["AI Job Matching"],
)


def format_match(match: JobMatch) -> dict:
    return {
        "id": match.id,
        "user_id": match.user_id,
        "resume_id": match.resume_id,
        "job_id": match.job_id,
        "match_percentage": match.match_percentage,
        "matched_skills": json.loads(match.matched_skills or "[]"),
        "missing_skills": json.loads(match.missing_skills or "[]"),
        "required_experience": match.required_experience,
        "candidate_experience": match.candidate_experience,
        "experience_gap": match.experience_gap,
        "score_breakdown": match.score_breakdown,
        "recommendation": match.recommendation,
    }


def get_user_and_resume(
    user_id: int,
    resume_id: int,
    db: Session,
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == user_id,
        )
        .first()
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found for this user",
        )

    return user, resume


def analyze_single_job(user, resume, job):
    return calculate_match(
        resume_skills=resume.skills or [],
        resume_text=resume.extracted_text or "",
        experience_years=user.experience_years or 0,
        job_title=job.title,
        job_description=(
            f"{job.experience or ''}\n"
            f"{job.title}\n"
            f"{job.description or ''}"
        ),
    )


def create_recommendation(job, comparison: dict) -> str:
    return generate_recommendation(
        job_title=job.title,
        company=job.company,
        match_percentage=comparison["match_percentage"],
        matched_skills=comparison["matched_skills"],
        missing_skills=comparison["missing_skills"],
        candidate_experience=comparison["candidate_experience"],
        required_experience=comparison["required_experience"],
        experience_gap=comparison["experience_gap"],
        score_breakdown=comparison["score_breakdown"],
    )


def save_or_update_match(
    db: Session,
    user_id: int,
    resume_id: int,
    job_id: int,
    comparison: dict,
    recommendation: str,
):
    match = (
        db.query(JobMatch)
        .filter(
            JobMatch.user_id == user_id,
            JobMatch.resume_id == resume_id,
            JobMatch.job_id == job_id,
        )
        .first()
    )

    if not match:
        match = JobMatch(
            user_id=user_id,
            resume_id=resume_id,
            job_id=job_id,
        )
        db.add(match)

    match.match_percentage = comparison["match_percentage"]
    match.matched_skills = json.dumps(
        comparison["matched_skills"]
    )
    match.missing_skills = json.dumps(
        comparison["missing_skills"]
    )
    match.required_experience = comparison["required_experience"]
    match.candidate_experience = comparison["candidate_experience"]
    match.experience_gap = comparison["experience_gap"]
    match.score_breakdown = comparison["score_breakdown"]
    match.recommendation = recommendation

    return match


@router.post(
    "/analyze/{job_id}",
    response_model=MatchResponse,
)
def analyze_job_match(
    job_id: int,
    payload: MatchAnalyzeRequest,
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    user, resume = get_user_and_resume(
        payload.user_id,
        payload.resume_id,
        db,
    )

    try:
        result = analyze_single_job(user, resume, job)

        recommendation = create_recommendation(
            job,
            result,
        )

        match = save_or_update_match(
            db=db,
            user_id=user.id,
            resume_id=resume.id,
            job_id=job.id,
            comparison=result,
            recommendation=recommendation,
        )

        db.commit()
        db.refresh(match)

        return format_match(match)

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        logger.exception(
            "Job matching failed for job_id=%s",
            job_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze job match",
        )


@router.get(
    "/",
    response_model=list[MatchResponse],
)
def get_job_matches(
    user_id: int,
    db: Session = Depends(get_db),
):
    matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == user_id)
        .order_by(JobMatch.match_percentage.desc())
        .all()
    )

    return [
        format_match(match)
        for match in matches
    ]


@router.get(
    "/{match_id}",
    response_model=MatchResponse,
)
def get_job_match(
    match_id: int,
    user_id: int,
    db: Session = Depends(get_db),
):
    match = (
        db.query(JobMatch)
        .filter(
            JobMatch.id == match_id,
            JobMatch.user_id == user_id,
        )
        .first()
    )

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Job match not found",
        )

    return format_match(match)


@router.post("/analyze-all")
def analyze_all_jobs(
    payload: MatchAllRequest,
    db: Session = Depends(get_db),
):
    user, resume = get_user_and_resume(
        payload.user_id,
        payload.resume_id,
        db,
    )

    jobs = (
        db.query(Job)
        .filter(Job.status == "discovered")
        .order_by(Job.created_at.desc())
        .all()
    )

    created = 0
    updated = 0
    skipped = 0
    checked = 0
    results = []

    try:
        for job in jobs:
            if checked >= payload.limit:
                break

            if not is_target_role(job.title):
                skipped += 1
                continue

            if not is_target_location(job.location or ""):
                skipped += 1
                continue

            comparison = analyze_single_job(
                user,
                resume,
                job,
            )

            if not comparison["required_skills"]:
                skipped += 1
                continue

            recommendation = create_recommendation(
                job,
                comparison,
            )

            existing = (
                db.query(JobMatch)
                .filter(
                    JobMatch.user_id == user.id,
                    JobMatch.resume_id == resume.id,
                    JobMatch.job_id == job.id,
                )
                .first()
            )

            save_or_update_match(
                db=db,
                user_id=user.id,
                resume_id=resume.id,
                job_id=job.id,
                comparison=comparison,
                recommendation=recommendation,
            )

            if existing:
                updated += 1
            else:
                created += 1

            checked += 1

            results.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company,
                "match_percentage": comparison["match_percentage"],
                "matched_skills": comparison["matched_skills"],
                "missing_skills": comparison["missing_skills"],
                "required_experience": comparison["required_experience"],
                "candidate_experience": comparison["candidate_experience"],
                "experience_gap": comparison["experience_gap"],
                "score_breakdown": comparison["score_breakdown"],
                "recommendation": recommendation,
            })

        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Bulk job matching failed")

        raise HTTPException(
            status_code=500,
            detail="Bulk job matching failed",
        )

    return {
        "message": "Bulk job matching completed",
        "total_jobs_checked": checked,
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "results": results,
    }
