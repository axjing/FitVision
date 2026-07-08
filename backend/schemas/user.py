"""User schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class UserCreate(BaseModel):
    username: str
    height: float | None = None
    weight: float | None = None


class UserOut(BaseModel):
    user_id: int
    username: str
    height: float | None
    weight: float | None
    create_time: datetime

    model_config = {"from_attributes": True}
