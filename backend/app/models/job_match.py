
from sqlalchemy import (
    Column,
    Integer,
    Float,
    Text,
    ForeignKey,
    DateTime,
    JSON,
)
from sqlalchemy.sql import func

from app.core.database import Base


class JobMatch(Base):
    __tablename__ = "job_matches"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    match_percentage = Column(Float, nullable=False)

    matched_skills = Column(Text)
    missing_skills = Column(Text)
    recommendation = Column(Text)

    # New matching analysis fields
    required_experience = Column(Float, nullable=True)
    candidate_experience = Column(Float, nullable=True)
    experience_gap = Column(Float, nullable=True)
    score_breakdown = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
