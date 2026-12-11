
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ResumeResponse(BaseModel):

    id: int
    filename: str
    skills: Optional[list] = None
    experience_summary: Optional[str] = None
    total_experience: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True
    )
