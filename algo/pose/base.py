"""Abstract base class for pose estimation models."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
import numpy.typing as npt

from algo.types import DetectionResult


class PoseEstimator(ABC):
    """Abstract interface for all pose estimation models."""

    def __init__(self, model_path: str | None = None, device: str = "auto") -> None:
        self.model_path = model_path
        self.device = device

    @abstractmethod
    def predict(self, image: npt.NDArray[np.uint8]) -> DetectionResult:
        """Run pose estimation on a single image.

        Args:
            image: BGR or RGB image as numpy array (H, W, 3).

        Returns:
            DetectionResult with keypoints (17, 3) array and metadata.
        """

    def predict_batch(
        self, images: list[npt.NDArray[np.uint8]]
    ) -> list[DetectionResult]:
        """Run pose estimation on multiple images.

        Default implementation calls predict() for each image.
        Subclasses may override for true batch inference.
        """
        return [self.predict(img) for img in images]

    @abstractmethod
    def release(self) -> None:
        """Release GPU memory and model resources."""
