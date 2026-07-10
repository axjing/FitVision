"""Joint angle calculation from COCO keypoints."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from algo.types import KeypointsArray
from algo.utils.keypoint_schema import (
    LEFT_ELBOW_ANGLE_INDICES,
    LEFT_HIP_ANGLE_INDICES,
    LEFT_KNEE_ANGLE_INDICES,
    RIGHT_ELBOW_ANGLE_INDICES,
    RIGHT_HIP_ANGLE_INDICES,
    RIGHT_KNEE_ANGLE_INDICES,
)


def compute_angle(
    p1: npt.NDArray[np.float64],
    p2: npt.NDArray[np.float64],
    p3: npt.NDArray[np.float64],
) -> float:
    """Compute the angle at p2 formed by p1-p2-p3.

    Args:
        p1: First point (x, y).
        p2: Vertex point (x, y).
        p3: Third point (x, y).

    Returns:
        Angle in degrees (0-180).
    """
    v1 = p1 - p2  # vector from p2 to p1
    v2 = p3 - p2  # vector from p2 to p3

    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 < 1e-6 or norm2 < 1e-6:
        return 0.0

    cos_angle = np.clip(np.dot(v1, v2) / (norm1 * norm2), -1.0, 1.0)
    return float(np.degrees(np.arccos(cos_angle)))


def compute_joint_angles(keypoints: KeypointsArray) -> dict[str, float]:
    """Compute all major joint angles from COCO keypoints.

    Args:
        keypoints: (17, 3) array of x, y, confidence.

    Returns:
        Dictionary mapping joint name to angle in degrees.
    """
    kpts_2d = keypoints[:, :2]  # (17, 2)
    conf = keypoints[:, 2]  # (17,)

    angles: dict[str, float] = {}

    angle_defs = {
        "left_knee": LEFT_KNEE_ANGLE_INDICES,
        "right_knee": RIGHT_KNEE_ANGLE_INDICES,
        "left_elbow": LEFT_ELBOW_ANGLE_INDICES,
        "right_elbow": RIGHT_ELBOW_ANGLE_INDICES,
        "left_hip": LEFT_HIP_ANGLE_INDICES,
        "right_hip": RIGHT_HIP_ANGLE_INDICES,
    }

    for name, (i1, i2, i3) in angle_defs.items():
        # Check confidence of all three points
        if conf[i1] < 0.3 or conf[i2] < 0.3 or conf[i3] < 0.3:
            angles[name] = 0.0
        else:
            angles[name] = compute_angle(kpts_2d[i1], kpts_2d[i2], kpts_2d[i3])

    # Torso tilt: angle between nose-hip midpoint vertical
    nose = kpts_2d[0]
    left_hip = kpts_2d[11]
    right_hip = kpts_2d[12]
    hip_mid = (left_hip + right_hip) / 2

    if conf[0] > 0.3 and conf[11] > 0.3 and conf[12] > 0.3:
        # Vector from hip midpoint to nose
        torso_vec = nose - hip_mid
        # Vertical vector (pointing up)
        vertical = np.array([0.0, -1.0])
        norm_t = np.linalg.norm(torso_vec)
        if norm_t > 1e-6:
            cos_tilt = np.clip(np.dot(torso_vec, vertical) / norm_t, -1.0, 1.0)
            angles["torso_tilt"] = float(np.degrees(np.arccos(cos_tilt)))
        else:
            angles["torso_tilt"] = 0.0
    else:
        angles["torso_tilt"] = 0.0

    return angles


def compute_limb_length(keypoints: KeypointsArray, idx1: int, idx2: int) -> float:
    """Compute distance between two keypoints.

    Args:
        keypoints: (17, 3) array.
        idx1: Index of first keypoint.
        idx2: Index of second keypoint.

    Returns:
        Euclidean distance.
    """
    p1 = keypoints[idx1, :2]
    p2 = keypoints[idx2, :2]
    return float(np.linalg.norm(p1 - p2))


def compute_body_scale(keypoints: KeypointsArray) -> float:
    """Estimate body scale from torso length (shoulder to hip).

    Used for normalizing joint angles and positions.
    """
    left_scale = compute_limb_length(keypoints, 5, 11)  # shoulder to hip
    right_scale = compute_limb_length(keypoints, 6, 12)  # shoulder to hip
    return (left_scale + right_scale) / 2.0
