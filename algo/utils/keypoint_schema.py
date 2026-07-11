"""COCO keypoint schema and skeleton topology."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

# COCO 17 keypoint names in order
COCO_KEYPOINTS: list[str] = [
    "nose",  # 0
    "left_eye",  # 1
    "right_eye",  # 2
    "left_ear",  # 3
    "right_ear",  # 4
    "left_shoulder",  # 5
    "right_shoulder",  # 6
    "left_elbow",  # 7
    "right_elbow",  # 8
    "left_wrist",  # 9
    "right_wrist",  # 10
    "left_hip",  # 11
    "right_hip",  # 12
    "left_knee",  # 13
    "right_knee",  # 14
    "left_ankle",  # 15
    "right_ankle",  # 16
]

# COCO skeleton: pairs of keypoint indices for drawing connections
COCO_SKELETON: list[tuple[int, int]] = [
    (1, 3),  # left eye to left ear
    (2, 4),  # right eye to right ear
    (5, 7),  # left shoulder to left elbow
    (7, 9),  # left elbow to left wrist
    (6, 8),  # right shoulder to right elbow
    (8, 10),  # right elbow to right wrist
    (5, 6),  # left shoulder to right shoulder
    (5, 11),  # left shoulder to left hip
    (6, 12),  # right shoulder to right hip
    (11, 12),  # left hip to right hip
    (11, 13),  # left hip to left knee
    (13, 15),  # left knee to left ankle
    (12, 14),  # right hip to right knee
    (14, 16),  # right knee to right ankle
]

# Key point indices for angle calculations
# Left knee angle: left_hip(11) - left_knee(13) - left_ankle(15)
LEFT_KNEE_ANGLE_INDICES = (11, 13, 15)
RIGHT_KNEE_ANGLE_INDICES = (12, 14, 16)
# Left elbow angle: left_shoulder(5) - left_elbow(7) - left_wrist(9)
LEFT_ELBOW_ANGLE_INDICES = (5, 7, 9)
RIGHT_ELBOW_ANGLE_INDICES = (6, 8, 10)
# Left hip angle: left_shoulder(5) - left_hip(11) - left_knee(13)
LEFT_HIP_ANGLE_INDICES = (5, 11, 13)
RIGHT_HIP_ANGLE_INDICES = (6, 12, 14)
# Torso tilt: nose(0) - midpoint of hips(11,12) — computed separately


def keypoints_to_dict(
    keypoints_array: npt.NDArray[np.float32],
) -> dict[str, tuple[float, float, float]]:
    """Convert a (17, 3) keypoints array to a named dictionary."""
    return {
        name: (
            float(keypoints_array[i, 0]),
            float(keypoints_array[i, 1]),
            float(keypoints_array[i, 2]),
        )
        for i, name in enumerate(COCO_KEYPOINTS)
    }
