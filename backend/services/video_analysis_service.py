"""Video analysis service: runs offline analysis and persists results."""

from __future__ import annotations

import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import torch
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from algo.config import AlgoConfig
from algo.pipeline import InferencePipeline
from algo.types import PipelineResult
from backend.database import SessionFactory
from backend.models.action_detail import ActionDetail
from backend.models.action_template import ActionTemplate
from backend.models.training_record import TrainingRecord
from backend.schemas.upload import VideoUploadResponse


class VideoAnalysisService:
    """Processes uploaded video files through the offline analysis pipeline."""

    def __init__(self) -> None:
        self._upload_dir = (
            Path(__file__).resolve().parent.parent.parent / "data" / "uploads"
        )
        self._upload_dir.mkdir(parents=True, exist_ok=True)
        self._pipeline: InferencePipeline | None = None

    @property
    def upload_dir(self) -> Path:
        return self._upload_dir

    def _get_pipeline(self) -> InferencePipeline:
        """Lazily create and cache the inference pipeline."""
        if self._pipeline is None:
            self._pipeline = InferencePipeline(
                config=AlgoConfig.offline_high_precision()
            )
        return self._pipeline

    def run_analysis(self, video_path: str | Path) -> VideoUploadResponse:
        """Run full offline analysis on a video file.

        Args:
            video_path: Path to the video file.

        Returns:
            VideoUploadResponse with analysis summary.
        """
        pipeline = self._get_pipeline()
        pipeline.reset()

        start = time.time()
        try:
            results = pipeline.process_video(video_path)
            processing_time = time.time() - start
        finally:
            torch.cuda.empty_cache()

        summary = self._aggregate_results(results)
        record_id = self._save_to_db(summary, processing_time)

        return VideoUploadResponse(
            record_id=record_id,
            total_frames=len(results),
            total_count=summary["total_count"],
            avg_score=summary["avg_score"],
            total_calorie=summary["total_calorie"],
            actions_detected=summary["actions_detected"],
            processing_time_sec=round(processing_time, 1),
        )

    def release(self) -> None:
        """Release pipeline resources."""
        if self._pipeline is not None:
            self._pipeline.release()
            self._pipeline = None

    def _aggregate_results(
        self, results: list[PipelineResult]
    ) -> dict[str, Any]:
        """Aggregate frame-level results into session summary."""
        action_counts: dict[str, int] = defaultdict(int)
        scores: list[float] = []

        for r in results:
            if r.count is not None and r.count.count > 0:
                name = r.count.action_name
                if name not in ("unknown", "rest"):
                    action_counts[name] = max(
                        action_counts[name], r.count.count
                    )
            if r.quality is not None:
                scores.append(r.quality.total_score)

        total_count = sum(action_counts.values())
        avg_score = sum(scores) / len(scores) if scores else None

        return {
            "total_count": total_count,
            "avg_score": round(avg_score, 1) if avg_score else None,
            "total_calorie": None,
            "actions_detected": dict(action_counts),
        }

    def _save_to_db(
        self, summary: dict[str, Any], _processing_time: float
    ) -> int:
        """Persist analysis results to database."""
        db = SessionFactory()
        try:
            record = TrainingRecord(
                total_count=summary["total_count"],
                total_calorie=summary["total_calorie"],
                avg_score=summary["avg_score"],
            )
            db.add(record)
            db.flush()

            for action_name, count in summary["actions_detected"].items():
                template = db.execute(
                    select(ActionTemplate).where(
                        ActionTemplate.action_name == action_name
                    )
                ).scalar_one_or_none()

                detail = ActionDetail(
                    record_id=record.record_id,
                    action_id=template.action_id if template else None,
                    count=count,
                    error_tags=None,
                )
                db.add(detail)

            db.commit()
            return record.record_id
        except SQLAlchemyError:
            db.rollback()
            raise
        finally:
            db.close()
