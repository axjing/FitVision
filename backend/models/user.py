"""User model."""

from __future__ import annotations

from sqlalchemy import DateTime, Integer, Real, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from backend.database import Base


class User(Base):
    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    height: Mapped[float | None] = mapped_column(Real, nullable=True)
    weight: Mapped[float | None] = mapped_column(Real, nullable=True)
    create_time: Mapped[str] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    records = relationship("TrainingRecord", back_populates="user", cascade="all, delete-orphan")
