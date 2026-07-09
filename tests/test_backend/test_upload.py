"""Tests for video upload endpoint and analysis service."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.schemas.upload import VideoUploadResponse

client = TestClient(app)


def test_upload_invalid_extension():
    """Reject files with unsupported extensions."""
    response = client.post(
        "/api/upload",
        files={"file": ("test.txt", b"not a video", "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported format" in response.json()["detail"]


def test_upload_no_filename():
    """Reject uploads with empty filename."""
    response = client.post(
        "/api/upload",
        files={"file": ("", b"", "video/mp4")},
    )
    # FastAPI UploadFile returns 422 for empty filename
    assert response.status_code in (400, 422)


def test_upload_video_success():
    """Upload a video and get analysis results."""
    mock_result = VideoUploadResponse(
        record_id=1,
        total_frames=100,
        total_count=5,
        avg_score=75.0,
        total_calorie=None,
        actions_detected={"squat": 5},
        processing_time_sec=2.5,
    )
    with patch(
        "backend.routers.upload._analysis_service.run_analysis",
        return_value=mock_result,
    ):
        response = client.post(
            "/api/upload",
            files={"file": ("test.mp4", b"dummy", "video/mp4")},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["record_id"] == 1
    assert data["total_frames"] == 100
    assert data["total_count"] == 5
    assert data["actions_detected"] == {"squat": 5}
    assert data["processing_time_sec"] == 2.5


def test_upload_video_success_schema():
    """Verify VideoUploadResponse schema serialization."""
    result = VideoUploadResponse(
        record_id=1,
        total_frames=200,
        total_count=10,
        avg_score=80.5,
        total_calorie=25.0,
        actions_detected={"squat": 7, "pushup": 3},
        processing_time_sec=5.3,
    )

    dumped = result.model_dump()
    assert dumped["record_id"] == 1
    assert dumped["total_frames"] == 200
    assert dumped["total_count"] == 10
    assert dumped["avg_score"] == 80.5
    assert dumped["actions_detected"] == {"squat": 7, "pushup": 3}
    assert dumped["processing_time_sec"] == 5.3
