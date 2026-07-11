"""Inference pipeline.

Combines pose estimation, smoothing, action recognition, counting,
and scoring into a single per-frame processing step.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import numpy.typing as npt

from algo.config import AlgoConfig
from algo.pose.base import PoseEstimator
from algo.pose.registry import create_pose_estimator
from algo.recognition.classifier import RuleBasedClassifier
from algo.recognition.sliding_window import SlidingWindow
from algo.scoring.angles import compute_joint_angles
from algo.scoring.counter import ExerciseCounter
from algo.scoring.quality import QualityScorer
from algo.scoring.smoothing import KeypointSmoother
from algo.types import (
    ActionPrediction,
    PipelineResult,
)


class InferencePipeline:
    """Complete inference pipeline combining all algo modules.

    Usage:
        pipeline = InferencePipeline()
        result = pipeline.process_frame(bgr_frame)
        results = pipeline.process_video("workout.mp4")
    """

    def __init__(self, config: AlgoConfig | None = None) -> None:
        self.config = config or AlgoConfig.realtime()
        self._pose_estimator: PoseEstimator | None = None
        self._smoother = KeypointSmoother(self.config)
        self._window = SlidingWindow(self.config)
        self._classifier = RuleBasedClassifier()
        self._counter = ExerciseCounter(self.config)
        self._scorer = QualityScorer(self.config)
        self._frame_index = 0
        self._fps = 30.0
        self._current_action = "unknown"

    def _get_pose_estimator(self) -> PoseEstimator:
        if self._pose_estimator is None:
            self._pose_estimator = create_pose_estimator(
                model_name=self.config.pose_model,
                config=self.config,
            )
        return self._pose_estimator

    def process_frame(self, bgr_frame: npt.NDArray[np.uint8]) -> PipelineResult:
        """Process a single BGR frame through the full pipeline.

        Args:
            bgr_frame: OpenCV BGR image (H, W, 3).

        Returns:
            PipelineResult with keypoints, action, count, and quality.
        """
        timestamp = self._frame_index / self._fps if self._fps > 0 else 0.0
        result = PipelineResult(frame_index=self._frame_index, timestamp=timestamp)

        # 1. Pose estimation
        estimator = self._get_pose_estimator()
        detection = estimator.predict(bgr_frame)
        result.keypoints = detection.keypoints
        result.raw_detections.append(
            {
                "bbox": detection.bbox,
                "detection_confidence": detection.detection_confidence,
                "person_count": detection.person_count,
            }
        )

        if detection.person_count == 0:
            self._frame_index += 1
            return result

        # 2. Smoothing
        smoothed_kpts = self._smoother.smooth(detection.keypoints)
        result.keypoints = smoothed_kpts

        # 3. Joint angles
        joint_angles = compute_joint_angles(smoothed_kpts)

        # 4. Update classifier history and recognize action
        self._classifier.update(joint_angles)
        action_name, confidence = self._classifier.classify()

        if confidence > 0.3:
            self._current_action = action_name

        # 5. Update sliding window and count
        self._window.push(self._frame_index, smoothed_kpts)

        if self._current_action != "unknown" and self._current_action != "rest":
            result.count = self._counter.update(
                self._current_action, joint_angles, self._frame_index
            )

            # 6. Quality scoring
            result.quality = self._scorer.score(
                self._current_action, joint_angles, smoothed_kpts
            )

        # 7. Action prediction
        result.action = ActionPrediction(
            action_name=self._current_action,
            confidence=confidence,
            frame_start=max(0, self._frame_index - self.config.window_size),
            frame_end=self._frame_index,
            state="active" if confidence > 0.5 else "uncertain",
        )

        self._frame_index += 1
        return result

    def process_video(
        self,
        video_path: str | Path,
        max_frames: int | None = None,
    ) -> list[PipelineResult]:
        """Process an entire video file.

        Args:
            video_path: Path to video file.
            max_frames: Limit processing to N frames (for testing).

        Returns:
            List of PipelineResult for each processed frame.
        """
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise FileNotFoundError(f"Cannot open video: {video_path}")

        self._fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        results: list[PipelineResult] = []
        frame_count = 0

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                result = self.process_frame(frame)  # type: ignore[arg-type]
                results.append(result)
                frame_count += 1

                if max_frames and frame_count >= max_frames:
                    break
        finally:
            cap.release()

        return results

    def reset(self) -> None:
        """Reset all pipeline state for a new session."""
        self._smoother.reset()
        self._window.reset()
        self._classifier = RuleBasedClassifier()
        self._counter.reset()
        self._frame_index = 0
        self._current_action = "unknown"

    def release(self) -> None:
        """Release all model resources."""
        if self._pose_estimator is not None:
            self._pose_estimator.release()
            self._pose_estimator = None
        self._classifier.release()


def create_pipeline(
    mode: str = "realtime",
    config: AlgoConfig | None = None,
) -> InferencePipeline:
    """Factory function for creating inference pipelines.

    Args:
        mode: "realtime" or "offline".
        config: Override config.

    Returns:
        Configured InferencePipeline.
    """
    if config is None:
        if mode == "realtime":
            config = AlgoConfig.realtime()
        else:
            config = AlgoConfig.offline_high_precision()
    return InferencePipeline(config=config)
