
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.resume import Resume
from app.services.resume_service import extract_resume_text
from app.services.ai_resume_service import analyze_resume


router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"]
)

UPLOAD_DIR = Path("uploads/resumes")

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in [".pdf", ".docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX are supported"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Empty file"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 5 MB"
        )

    file_path = UPLOAD_DIR / (
        f"{uuid4().hex}{extension}"
    )

    try:

        file_path.write_bytes(content)

        resume_text = extract_resume_text(
            str(file_path)
        )

        # AI resume analysis
        analysis = analyze_resume(
            resume_text
        )

        resume = Resume(
            user_id=1,
            filename=Path(file.filename or "").name,
            file_path=str(file_path),
            extracted_text=resume_text,
            skills=analysis["skills"],
            experience_summary=analysis["experience_summary"],
            total_experience=analysis["total_experience"],
        )

        db.add(resume)
        db.commit()
        db.refresh(resume)

        return {
            "message": "Resume uploaded and analyzed",
            "resume_id": resume.id,
            "filename": resume.filename,
            "analysis": analysis,
        }

    except HTTPException:
        raise

    except Exception as exc:

        db.rollback()

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Resume processing failed: {exc}"
        )

    finally:
        await file.close()


@router.get("/")
def get_resumes(
    db: Session = Depends(get_db)
):

    return (
        db.query(Resume)
        .order_by(Resume.created_at.desc())
        .all()
    )


@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):

    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    return {
        "id": resume.id,
        "filename": resume.filename,
        "skills": resume.skills,
        "experience": resume.total_experience,
        "summary": resume.experience_summary,
    }
