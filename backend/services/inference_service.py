"""Inference service: manages algo pipeline and WebSocket sessions."""

from __future__ import annotations

import base64
from typing import Any

import cv2
import numpy as np

from algo.config import AlgoConfig
from algo.pipeline import InferencePipeline
from algo.templates.loader import load_all_templates


class InferenceService:
    """Manages the algo inference pipeline for real-time sessions."""

    def __init__(self) -> None:
        self._pipeline: InferencePipeline | None = None
        self._active_sessions: dict[str, dict[str, Any]] = {}

    def get_pipeline(self) -> InferencePipeline:
        if self._pipeline is None:
            self._pipeline = InferencePipeline(config=AlgoConfig.realtime())
        return self._pipeline

    def process_frame(self, bgr_frame: np.ndarray) -> dict[str, Any]:
        """Process a single frame and return WebSocket-friendly result."""
        pipeline = self.get_pipeline()
        result = pipeline.process_frame(bgr_frame)

        return {
            "frame_index": result.frame_index,
            "timestamp": result.timestamp,
            "keypoints": (
                result.keypoints.tolist()
                if result.keypoints is not None
                else None
            ),
            "action": (
                result.action.action_name
                if result.action
                else "unknown"
            ),
            "confidence": (
                result.action.confidence
                if result.action
                else 0.0
            ),
            "count": result.count.count if result.count else 0,
            "quality_score": (
                result.quality.total_score
                if result.quality
                else None
            ),
            "error_tags": (
                result.quality.error_tags
                if result.quality
                else []
            ),
        }

    def process_base64_frame(self, base64_data: str) -> dict[str, Any]:
        """Process a base64-encoded JPEG frame from WebSocket."""
        image_bytes = base64.b64decode(base64_data)
        np_arr = np.frombuffer(image_bytes, np.uint8)
        bgr_frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if bgr_frame is None:
            return {"error": "Failed to decode frame"}
        return self.process_frame(bgr_frame)

    def reset(self) -> None:
        if self._pipeline is not None:
            self._pipeline.reset()

    def get_action_templates(self) -> dict[str, Any]:
        return load_all_templates()

    def release(self) -> None:
        if self._pipeline is not None:
            self._pipeline.release()
            self._pipeline = None


# Global singleton
inference_service = InferenceService()
