
from pydantic import BaseModel, ConfigDict, Field


class MatchAnalyzeRequest(BaseModel):
    user_id: int = Field(gt=0)
    resume_id: int = Field(gt=0)


class MatchResponse(BaseModel):
    id: int
    user_id: int
    resume_id: int
    job_id: int

    match_percentage: float

    matched_skills: list[str]
    missing_skills: list[str]

    required_experience: float | None = None
    candidate_experience: float | None = None
    experience_gap: float | None = None

    score_breakdown: dict[str, float] | None = None

    recommendation: str | None = None

    model_config = ConfigDict(from_attributes=True)


class MatchAllRequest(BaseModel):
    user_id: int = Field(gt=0)
    resume_id: int = Field(gt=0)
    limit: int = Field(default=100, ge=1, le=500)
