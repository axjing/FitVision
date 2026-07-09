"""Upload and analysis schemas."""

from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    """Response from video upload + analysis endpoint."""

    record_id: int
    total_frames: int
    total_count: int
    avg_score: float | None
    total_calorie: float | None
    actions_detected: dict[str, int]
    processing_time_sec: float
