"""Inference schemas for WebSocket communication."""

from __future__ import annotations

from pydantic import BaseModel


class InferenceFrame(BaseModel):
    """Single frame result returned via WebSocket."""

    frame_index: int
    timestamp: float
    keypoints: list[list[float]] | None = None  # (17, 3)
    action: str = "unknown"
    confidence: float = 0.0
    count: int = 0
    quality_score: float | None = None
    error_tags: list[str] = []
