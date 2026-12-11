
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.sql import func

from app.core.database import Base


class Resume(Base):

    __tablename__ = "resumes"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    filename = Column(
        String(255),
        nullable=False
    )

    file_path = Column(
        String(500),
        nullable=False
    )

    extracted_text = Column(Text)

    skills = Column(JSON, default=list)

    experience_summary = Column(Text)

    total_experience = Column(String(100))

    is_active = Column(
        String(10),
        default="true"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
