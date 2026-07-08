"""Core type definitions for the algorithm engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt


@dataclass(frozen=True)
class Keypoint17:
    """Single COCO keypoint with coordinates and confidence."""

    x: float
    y: float
    confidence: float = 1.0

    @property
    def is_visible(self) -> bool:
        return self.confidence > 0.3


COCO_KEYPOINT_COUNT = 17
KeypointsArray = npt.NDArray[np.float32]  # shape: (17, 3) - x, y, confidence


@dataclass
class KeypointFrame:
    """All keypoints detected in a single frame."""

    keypoints: KeypointsArray  # (17, 3)
    timestamp: float  # seconds from video start
    frame_index: int
    bbox: tuple[int, int, int, int] | None = None  # x1, y1, x2, y2


@dataclass
class DetectionResult:
    """Output from a pose estimation model."""

    keypoints: KeypointsArray  # (17, 3)
    bbox: tuple[int, int, int, int]  # x1, y1, x2, y2
    detection_confidence: float
    person_count: int = 1


@dataclass
class ActionPrediction:
    """Output from the action recognition module."""

    action_name: str
    confidence: float
    frame_start: int
    frame_end: int | None = None
    state: str = "unknown"  # e.g., "squat_down", "squat_up", "rest"


@dataclass
class CountResult:
    """Output from the counting module."""

    action_name: str
    count: int
    current_angle: dict[str, float] = field(default_factory=dict)
    rep_quality: list[float] = field(default_factory=list)


@dataclass
class QualityScore:
    """Multi-dimensional quality assessment."""

    total_score: float  # 0-100
    dimension_scores: dict[str, float] = field(default_factory=dict)
    error_tags: list[str] = field(default_factory=list)
    frame_annotations: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class PipelineResult:
    """Complete output from one pipeline step (per frame or per window)."""

    frame_index: int
    timestamp: float
    keypoints: KeypointsArray | None = None
    action: ActionPrediction | None = None
    count: CountResult | None = None
    quality: QualityScore | None = None
    raw_detections: list[dict[str, Any]] = field(default_factory=list)
