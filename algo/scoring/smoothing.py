"""Keypoint smoothing: Kalman filter and Savitzky-Golay."""

from __future__ import annotations

import numpy as np

from algo.config import AlgoConfig
from algo.types import KeypointsArray


class KalmanFilter1D:
    """Simple 1D Kalman filter for smoothing a single value stream.

    State: [position, velocity]
    Measurement: position only
    """

    def __init__(
        self,
        process_noise: float = 0.01,
        measurement_noise: float = 0.1,
        initial_value: float = 0.0,
    ) -> None:
        self.process_noise = process_noise
        self.measurement_noise = measurement_noise

        # State: [pos, vel]
        self.x = np.array([[initial_value], [0.0]])

        # State transition matrix (constant velocity model)
        self.F = np.array([[1.0, 1.0], [0.0, 1.0]])

        # Measurement matrix
        self.H = np.array([[1.0, 0.0]])

        # Process noise covariance
        self.Q = np.eye(2) * process_noise

        # Measurement noise covariance
        self.R = np.array([[measurement_noise]])

        # Estimate covariance
        self.P = np.eye(2) * 1.0

    def update(self, measurement: float) -> float:
        """Update filter with a new measurement.

        Args:
            measurement: New observed position.

        Returns:
            Smoothed position.
        """
        z = np.array([[measurement]])

        # Predict
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q

        # Update
        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(2) - K @ self.H) @ self.P

        return float(self.x[0, 0])

    def reset(self, value: float = 0.0) -> None:
        self.x = np.array([[value], [0.0]])
        self.P = np.eye(2) * 1.0


class KeypointSmoother:
    """Smooths all 17 keypoints across frames using per-dimension Kalman filters."""

    def __init__(self, config: AlgoConfig | None = None) -> None:
        self.config = config or AlgoConfig()
        # 17 keypoints * 2 coordinates (x, y) = 34 filters
        self._filters: list[KalmanFilter1D] = []
        self._initialized = False

    def _init_filters(self, initial_keypoints: KeypointsArray) -> None:
        """Initialize 34 Kalman filters from first frame."""
        self._filters = []
        for i in range(17):
            for j in range(2):  # x, y
                self._filters.append(
                    KalmanFilter1D(
                        process_noise=self.config.kalman_process_noise,
                        measurement_noise=self.config.kalman_measurement_noise,
                        initial_value=float(initial_keypoints[i, j]),
                    )
                )
        self._initialized = True

    def smooth(
        self,
        keypoints: KeypointsArray,
        confidences: np.ndarray | None = None,
    ) -> KeypointsArray:
        """Smooth keypoints using Kalman filters.

        Args:
            keypoints: (17, 3) array of x, y, confidence.
            confidences: Optional (17,) array. Low confidence keypoints
                skip the filter update and keep previous state.

        Returns:
            Smoothed (17, 3) array with original confidences.
        """
        if not self._initialized:
            self._init_filters(keypoints)

        smoothed = keypoints.copy()
        threshold = self.config.low_confidence_threshold
        idx = 0

        for i in range(17):
            for j in range(2):
                val = float(keypoints[i, j])
                conf = float(keypoints[i, 2])
                # Use provided confidences or fall back to keypoints confidence
                effective_conf = (
                    confidences[i] if confidences is not None else conf
                )

                if effective_conf < threshold:
                    # Low confidence: skip update, keep previous estimate
                    smoothed[i, j] = float(self._filters[idx].x[0, 0])
                else:
                    smoothed[i, j] = self._filters[idx].update(val)
                idx += 1

        # Preserve original confidences
        smoothed[:, 2] = keypoints[:, 2]
        return smoothed

    def reset(self) -> None:
        self._filters = []
        self._initialized = False
