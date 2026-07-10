"""Video upload and offline analysis routes."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from backend.schemas.upload import VideoUploadResponse
from backend.services.video_analysis_service import VideoAnalysisService

router = APIRouter(prefix="/api", tags=["upload"])

_analysis_service = VideoAnalysisService()

ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


@router.post("/upload", response_model=VideoUploadResponse)
def upload_video(file: UploadFile) -> VideoUploadResponse:
    """Upload a video file and run offline analysis."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {ext}. Allowed: {ALLOWED_EXTENSIONS}",
        )

    # Save uploaded file with unique name to avoid collisions
    save_path = _analysis_service.upload_dir / f"upload_{uuid.uuid4().hex}{ext}"
    try:
        with open(save_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except OSError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {e}",
        ) from e

    # Run analysis
    try:
        result = _analysis_service.run_analysis(save_path)
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    return result
