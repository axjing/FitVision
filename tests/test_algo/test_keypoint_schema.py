"""Tests for COCO keypoint schema."""

import pytest

from algo.utils.keypoint_schema import (
    COCO_KEYPOINTS,
    COCO_SKELETON,
    LEFT_KNEE_ANGLE_INDICES,
    keypoints_to_dict,
)


def test_keypoint_count():
    assert len(COCO_KEYPOINTS) == 17


def test_keypoint_names():
    assert COCO_KEYPOINTS[0] == "nose"
    assert COCO_KEYPOINTS[5] == "left_shoulder"
    assert COCO_KEYPOINTS[11] == "left_hip"
    assert COCO_KEYPOINTS[16] == "right_ankle"


def test_skeleton_pairs():
    assert len(COCO_SKELETON) == 14
    # Left shoulder to left elbow
    assert (5, 7) in COCO_SKELETON


def test_knee_angle_indices():
    # hip-knee-ankle
    assert LEFT_KNEE_ANGLE_INDICES == (11, 13, 15)


def test_keypoints_to_dict():
    import numpy as np
    arr = np.zeros((17, 3), dtype=np.float32)
    arr[0] = [100.0, 50.0, 0.9]
    result = keypoints_to_dict(arr)
    assert "nose" in result
    assert result["nose"] == pytest.approx((100.0, 50.0, 0.9), abs=1e-5)
