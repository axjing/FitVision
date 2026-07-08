"""Training record model."""

from __future__ import annotations

from sqlalchemy import DateTime, ForeignKey, Integer, Real
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from backend.database import Base


class TrainingRecord(Base):
    __tablename__ = "training_record"

    record_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=True
    )
    start_time: Mapped[str] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    end_time: Mapped[str | None] = mapped_column(DateTime, nullable=True)
    total_count: Mapped[int] = mapped_column(Integer, default=0)
    total_calorie: Mapped[float | None] = mapped_column(Real, nullable=True)
    avg_score: Mapped[float | None] = mapped_column(Real, nullable=True)

    user = relationship("User", back_populates="records")
    details = relationship("ActionDetail", back_populates="record", cascade="all, delete-orphan")
