"""Action template model."""

from __future__ import annotations

from sqlalchemy import Integer, Real, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class ActionTemplate(Base):
    __tablename__ = "action_template"

    action_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    action_name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    action_type: Mapped[str] = mapped_column(String(32), nullable=False)
    standard_keypoints: Mapped[str | None] = mapped_column(Text, nullable=True)
    score_rules: Mapped[str | None] = mapped_column(Text, nullable=True)
    calorie_per_min: Mapped[float | None] = mapped_column(Real, nullable=True)
