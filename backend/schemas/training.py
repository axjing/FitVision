"""Training record schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, field_validator


class TrainingRecordOut(BaseModel):
    record_id: int
    user_id: int | None
    start_time: datetime
    end_time: datetime | None
    total_count: int
    total_calorie: float | None
    avg_score: float | None

    model_config = {"from_attributes": True}


class TrainingDetailOut(BaseModel):
    detail_id: int
    record_id: int
    action_id: int | None
    count: int
    avg_score: float | None
    error_tags: list[str] | None
    timestamp: datetime

    model_config = {"from_attributes": True}

    @field_validator("error_tags", mode="before")
    @classmethod
    def parse_error_tags(cls, value: Any) -> list[str] | None:
        if value is None or isinstance(value, list):
            return value
        if isinstance(value, str):
            if not value.strip():
                return None
            return [tag.strip() for tag in value.split(",") if tag.strip()]
        return None


class TrainingRecordWithDetails(TrainingRecordOut):
    details: list[TrainingDetailOut] = []


class RecordListResponse(BaseModel):
    """Paginated record list."""
    items: list[TrainingRecordOut]
    total: int
    page: int
    page_size: int
