"""Tests for Kalman filter smoothing."""

import numpy as np

from algo.scoring.smoothing import KalmanFilter1D, KeypointSmoother


def test_kalman_reduces_variance():
    """Kalman filter should smooth noisy measurements."""
    kf = KalmanFilter1D(
        process_noise=0.001,
        measurement_noise=1.0,
        initial_value=100.0,
    )

    # Noisy measurements around 100
    measurements = [100.0 + np.random.randn() * 5.0 for _ in range(20)]
    smoothed = [kf.update(m) for m in measurements]

    # Smoothed values should have lower variance
    assert np.var(smoothed[-10:]) < np.var(measurements[-10:])


def test_keypoint_smoother():
    """Keypoint smoother should return same-shape array."""
    smoother = KeypointSmoother()
    kpts = np.zeros((17, 3), dtype=np.float32)
    kpts[:, 0] = np.arange(17, dtype=np.float32)  # x
    kpts[:, 1] = np.arange(17, dtype=np.float32)  # y
    kpts[:, 2] = 0.9  # confidence

    smoothed = smoother.smooth(kpts)
    assert smoothed.shape == (17, 3)
    # Values should be close to input (not exactly equal due to filtering)
    assert np.allclose(smoothed[:, 0], kpts[:, 0], atol=5.0)


def test_low_confidence_handling():
    """Low confidence keypoints should use filter estimate."""
    smoother = KeypointSmoother()
    kpts = np.zeros((17, 3), dtype=np.float32)
    kpts[:, 2] = 0.9
    smoothed1 = smoother.smooth(kpts)

    # Now make some keypoints low confidence
    kpts2 = kpts.copy()
    kpts2[0, 2] = 0.1  # nose has low confidence
    kpts2[0, 0] = 999.0  # jump x coordinate
    smoothed2 = smoother.smooth(kpts2)

    # Low confidence point should not jump as much
    assert abs(float(smoothed2[0, 0]) - 999.0) > 1.0
