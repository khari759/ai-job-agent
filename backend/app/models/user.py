from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)

    experience_years = Column(Integer, default=4)
    preferred_location = Column(String(150), default="Hyderabad")
    preferred_roles = Column(String(500))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )