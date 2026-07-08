"""Action detail model."""

from __future__ import annotations

from sqlalchemy import DateTime, ForeignKey, Integer, Real, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from backend.database import Base


class ActionDetail(Base):
    __tablename__ = "action_detail"

    detail_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("training_record.record_id"), nullable=False
    )
    action_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    count: Mapped[int] = mapped_column(Integer, default=0)
    avg_score: Mapped[float | None] = mapped_column(Real, nullable=True)
    error_tags: Mapped[str | None] = mapped_column(Text, nullable=True)
    timestamp: Mapped[str] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    record = relationship("TrainingRecord", back_populates="details")
