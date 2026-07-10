"""Tests for video upload endpoint and analysis service."""

from __future__ import annotations

from unittest.mock import patch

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


def test_upload_generates_unique_save_path():
    """Two uploads with same filename produce different save paths."""
    mock_result = VideoUploadResponse(
        record_id=1,
        total_frames=10,
        total_count=1,
        avg_score=80.0,
        total_calorie=None,
        actions_detected={},
        processing_time_sec=0.5,
    )

    paths_seen: list[str] = []

    for _ in range(2):
        with patch(
            "backend.routers.upload._analysis_service.run_analysis",
            return_value=mock_result,
        ) as mock_analyze:
            client.post(
                "/api/upload",
                files={"file": ("same.mp4", b"x" * 100, "video/mp4")},
            )
            call_args = mock_analyze.call_args
            save_path = call_args[0][0]
            paths_seen.append(str(save_path))

    assert len(paths_seen) == 2
    assert paths_seen[0] != paths_seen[1]


def test_save_to_db_populates_action_id():
    """_save_to_db should look up action_id from ActionTemplate by action_name."""
    from sqlalchemy import create_engine, select

    from backend.database import Base
    from backend.models.action_detail import ActionDetail
    from backend.models.action_template import ActionTemplate
    from backend.services.video_analysis_service import VideoAnalysisService

    # Use an in-memory database isolated from the production DB
    test_engine = create_engine("sqlite:///:memory:")
    TestSessionFactory = __import__("sqlalchemy.orm", fromlist=["sessionmaker"]).sessionmaker(
        bind=test_engine, autocommit=False, autoflush=False
    )

    # Create tables
    Base.metadata.create_all(bind=test_engine)

    # Patch SessionFactory so the service uses the in-memory DB
    with patch("backend.services.video_analysis_service.SessionFactory", TestSessionFactory):
        db = TestSessionFactory()
        try:
            # Insert a template
            template = ActionTemplate(
                action_name="squat",
                action_type="strength",
                calorie_per_min=5.0,
            )
            db.add(template)
            db.flush()
            template_id = template.action_id

            summary = {
                "total_count": 5,
                "avg_score": 75.0,
                "total_calorie": None,
                "actions_detected": {"squat": 5},
            }
            service = VideoAnalysisService()
            record_id = service._save_to_db(summary, 2.5)

            # Verify the detail has the correct action_id
            detail = db.execute(
                select(ActionDetail).where(ActionDetail.record_id == record_id)
            ).scalar_one_or_none()

            assert detail is not None
            assert detail.action_id == template_id
        finally:
            db.close()


def test_aggregate_uses_max_count_with_unknown_gaps():
    """When action switches to unknown then back, use max count."""
    from algo.types import CountResult, PipelineResult, QualityScore

    from backend.services.video_analysis_service import VideoAnalysisService

    results: list[PipelineResult] = [
        PipelineResult(frame_index=0, timestamp=0.0),
        PipelineResult(frame_index=50, timestamp=1.67),
        PipelineResult(frame_index=100, timestamp=3.33),
    ]
    results[0].count = CountResult(
        action_name="squat", count=3, current_angle={}
    )
    results[0].quality = QualityScore(total_score=80.0)
    results[1].count = None
    results[1].quality = QualityScore(total_score=70.0)
    results[2].count = CountResult(
        action_name="squat", count=2, current_angle={}
    )
    results[2].quality = QualityScore(total_score=85.0)

    service = VideoAnalysisService()
    summary = service._aggregate_results(results)

    assert summary["total_count"] == 3
    assert summary["actions_detected"] == {"squat": 3}
