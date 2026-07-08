"""Abstract base class for action recognition models."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from algo.types import ActionPrediction


class ActionRecognizer(ABC):
    """Abstract interface for action recognition models."""

    @abstractmethod
    def predict(self, keypoint_sequence: np.ndarray) -> ActionPrediction:
        """Predict action from a sequence of keypoints.

        Args:
            keypoint_sequence: (window_size, 17, 3) array of normalized keypoints.

        Returns:
            ActionPrediction with action name and confidence.
        """

    @abstractmethod
    def release(self) -> None:
        """Release model resources."""
