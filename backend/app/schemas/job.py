
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


# CREATE JOB
class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    company: str = Field(min_length=2, max_length=255)
    location: Optional[str] = None
    source: str = Field(min_length=2, max_length=50)
    source_job_id: Optional[str] = None
    job_url: HttpUrl
    description: Optional[str] = None
    experience: Optional[str] = None
    salary: Optional[str] = None


# UPDATE JOB
class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2)
    company: Optional[str] = Field(default=None, min_length=2)
    location: Optional[str] = None
    description: Optional[str] = None
    experience: Optional[str] = None
    salary: Optional[str] = None
    status: Optional[str] = None


# NORMAL JOB RESPONSE
class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str]
    source: str
    source_job_id: Optional[str]
    job_url: str
    description: Optional[str]
    experience: Optional[str]
    salary: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)


# SINGLE RECOMMENDED JOB
class JobRecommendationItem(BaseModel):
    ranking_position: int

    job_id: int
    title: str
    company: str
    location: Optional[str]
    source: str
    job_url: str
    description: Optional[str]
    experience: Optional[str]
    salary: Optional[str]
    status: str
    job_created_at: Optional[datetime] = None

    match_id: int
    match_percentage: float
    match_category: str

    matched_skills: list[str]
    missing_skills: list[str]

    required_experience: Optional[float] = None
    candidate_experience: Optional[float] = None
    experience_gap: Optional[float] = None

    score_breakdown: Optional[dict[str, float]] = None
    recommendation: Optional[str] = None

    location_type: str


# PAGINATED RECOMMENDATION RESPONSE
class JobRecommendationResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[JobRecommendationItem]
