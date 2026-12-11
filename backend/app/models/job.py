
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    UniqueConstraint,
)
from sqlalchemy.sql import func

from app.core.database import Base


class Job(Base):

    __tablename__ = "jobs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    title = Column(String(255), nullable=False)

    company = Column(String(255), nullable=False)

    location = Column(String(255))

    source = Column(String(50), nullable=False)

    source_job_id = Column(String(255))

    job_url = Column(
        String(2048),
        unique=True,
        nullable=False
    )

    description = Column(Text)

    experience = Column(String(100))

    salary = Column(String(100))

    status = Column(
        String(50),
        default="discovered",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "source",
            "source_job_id",
            name="uq_source_job"
        ),
    )
