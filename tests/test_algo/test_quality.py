"""Tests for quality scoring."""

import pytest
from algo.scoring.quality import QualityScorer


def test_amplitude_score_does_not_collapse_for_missing_angle() -> None:
    """A single undetected angle should not collapse the score to near zero."""
    scorer = QualityScorer()

    # Squat with knee and hip angles in range, but torso_tilt = 0 (undetected)
    joint_angles: dict[str, float] = {"knee": 100.0, "hip": 90.0, "torso_tilt": 0.0}

    score = scorer._score_amplitude(joint_angles, "squat")

    # With multiplicative approach: 100 * 1.0 * 1.0 * 0.5 = 50
    # Should be reasonable, not collapsed below 30
    assert score > 30.0


def test_amplitude_score_reasonable_for_good_form() -> None:
    """Good form should score above 80."""
    scorer = QualityScorer()

    joint_angles: dict[str, float] = {"knee": 95.0, "hip": 85.0, "torso_tilt": 10.0}

    score = scorer._score_amplitude(joint_angles, "squat")

    assert score > 80.0


def test_amplitude_average_not_multiplicative() -> None:
    """Multiple minor deviations should not compound multiplicatively."""
    scorer = QualityScorer()

    # Each angle is slightly outside its range (minor deviations)
    joint_angles: dict[str, float] = {"knee": 75.0, "hip": 70.0, "torso_tilt": 25.0}

    score = scorer._score_amplitude(joint_angles, "squat")

    # Each individual deviation is moderate; averaging should keep it reasonable
    assert score > 30.0


def test_amplitude_single_undetected_neutral_score() -> None:
    """A single undetected angle with others perfect should yield ~75."""
    scorer = QualityScorer()

    # Two perfect angles (100 each) and one undetected (50)
    joint_angles: dict[str, float] = {"knee": 100.0, "hip": 90.0, "torso_tilt": 0.0}

    score = scorer._score_amplitude(joint_angles, "squat")

    # Average: (100 + 100 + 50) / 3 = ~83.3
    assert score > 70.0


def test_amplitude_unknown_action_default() -> None:
    """Unknown actions should return default 50.0."""
    scorer = QualityScorer()

    score = scorer._score_amplitude({"knee": 100.0}, "unknown_exercise")

    assert score == 50.0


def test_amplitude_all_undetected_returns_fifty() -> None:
    """All undetected angles should return neutral 50.0."""
    scorer = QualityScorer()

    joint_angles: dict[str, float] = {"knee": 0.0, "hip": 0.0, "torso_tilt": 0.0}

    score = scorer._score_amplitude(joint_angles, "squat")

    assert score == 50.0
