"""Tests for joint angle calculation."""

import numpy as np

from algo.scoring.angles import compute_angle, compute_joint_angles


def test_right_angle():
    """Points forming a 90-degree angle at origin."""
    p1 = np.array([1.0, 0.0])
    p2 = np.array([0.0, 0.0])
    p3 = np.array([0.0, 1.0])
    angle = compute_angle(p1, p2, p3)
    assert abs(angle - 90.0) < 0.1


def test_straight_angle():
    """Points forming a straight line (180 degrees)."""
    p1 = np.array([-1.0, 0.0])
    p2 = np.array([0.0, 0.0])
    p3 = np.array([1.0, 0.0])
    angle = compute_angle(p1, p2, p3)
    assert abs(angle - 180.0) < 0.1


def test_zero_angle():
    """Same direction vectors (0 degrees)."""
    p1 = np.array([1.0, 0.0])
    p2 = np.array([0.0, 0.0])
    p3 = np.array([2.0, 0.0])
    angle = compute_angle(p1, p2, p3)
    assert abs(angle - 0.0) < 0.1


def test_compute_joint_angles():
    """Test joint angle computation with synthetic standing person."""
    # Create a synthetic standing person facing camera
    kpts = np.zeros((17, 3), dtype=np.float32)
    # Head
    kpts[0] = [100, 50, 0.9]   # nose
    # Shoulders
    kpts[5] = [80, 100, 0.9]   # left shoulder
    kpts[6] = [120, 100, 0.9]  # right shoulder
    # Elbows (arms at sides)
    kpts[7] = [75, 150, 0.9]   # left elbow
    kpts[8] = [125, 150, 0.9]  # right elbow
    # Wrists
    kpts[9] = [70, 200, 0.9]   # left wrist
    kpts[10] = [130, 200, 0.9] # right wrist
    # Hips
    kpts[11] = [85, 180, 0.9]  # left hip
    kpts[12] = [115, 180, 0.9] # right hip
    # Knees (standing straight)
    kpts[13] = [83, 250, 0.9]  # left knee
    kpts[14] = [117, 250, 0.9] # right knee
    # Ankles
    kpts[15] = [82, 320, 0.9]  # left ankle
    kpts[16] = [118, 320, 0.9] # right ankle

    angles = compute_joint_angles(kpts)

    # Standing: knees should be ~180 degrees (straight)
    assert angles["left_knee"] > 160.0
    assert angles["right_knee"] > 160.0
    # Torso should be mostly upright
    assert angles["torso_tilt"] < 20.0
