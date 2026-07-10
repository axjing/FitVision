"""Quality scoring: multi-dimensional exercise form assessment."""

from __future__ import annotations

from algo.config import AlgoConfig
from algo.types import KeypointsArray, QualityScore

# Expected angle ranges per action (min, max)
# When the action is at its "active" phase
ACTION_ANGLE_RANGES: dict[str, dict[str, tuple[float, float]]] = {
    "squat": {
        "knee": (85.0, 120.0),
        "hip": (80.0, 110.0),
        "torso_tilt": (0.0, 20.0),
    },
    "pushup": {
        "elbow": (20.0, 50.0),
        "torso_tilt": (0.0, 30.0),
    },
    "lunge": {
        "knee": (80.0, 120.0),
        "hip": (70.0, 100.0),
        "torso_tilt": (0.0, 25.0),
    },
    "deadlift": {
        "hip": (40.0, 70.0),
        "torso_tilt": (0.0, 45.0),
    },
    "overhead_press": {
        "elbow": (150.0, 180.0),
        "torso_tilt": (0.0, 15.0),
    },
}


class QualityScorer:
    """Multi-dimensional exercise quality scoring.

    Evaluates:
    - Joint angle correctness (does the angle reach the target range?)
    - Body alignment (is the posture correct?)
    - Movement amplitude (is the range of motion sufficient?)
    """

    def __init__(self, config: AlgoConfig | None = None) -> None:
        self.config = config or AlgoConfig()

    def score(
        self,
        action_name: str,
        joint_angles: dict[str, float],
        keypoints: KeypointsArray | None = None,
    ) -> QualityScore:
        """Score exercise form quality.

        Args:
            action_name: Current detected action.
            joint_angles: Joint angles from angles.py.
            keypoints: Raw keypoints for amplitude calculation (optional).

        Returns:
            QualityScore with total (0-100), dimension scores, and error tags.
        """
        ranges = ACTION_ANGLE_RANGES.get(action_name)
        if ranges is None:
            return QualityScore(
                total_score=0.0,
                dimension_scores={},
                error_tags=["unknown_action"],
            )

        cfg = self.config
        angle_score = self._score_angles(ranges, joint_angles)
        alignment_score = self._score_alignment(joint_angles, action_name)
        amplitude_score = self._score_amplitude(joint_angles, action_name)

        total = (
            angle_score * cfg.angle_weight
            + alignment_score * cfg.alignment_weight
            + amplitude_score * cfg.amplitude_weight
        )

        error_tags = self._collect_errors(ranges, joint_angles)

        return QualityScore(
            total_score=round(total, 1),
            dimension_scores={
                "angle": round(angle_score, 1),
                "alignment": round(alignment_score, 1),
                "amplitude": round(amplitude_score, 1),
            },
            error_tags=error_tags,
        )

    def _score_angles(
        self,
        ranges: dict[str, tuple[float, float]],
        joint_angles: dict[str, float],
    ) -> float:
        """Score how well joint angles match expected ranges."""
        if not ranges:
            return 0.0

        scores = []
        for key, (min_val, max_val) in ranges.items():
            angle = joint_angles.get(key, 0.0)
            if angle == 0.0:
                scores.append(0.0)
                continue

            # Perfect if within range
            if min_val <= angle <= max_val:
                scores.append(100.0)
            else:
                # Penalize based on distance from range
                distance = (
                    min_val - angle if angle < min_val else angle - max_val
                )
                penalty = min(distance / 30.0, 1.0)  # max penalty at 30 degrees off
                scores.append((1.0 - penalty) * 100.0)

        return sum(scores) / len(scores) if scores else 0.0

    def _score_alignment(
        self,
        joint_angles: dict[str, float],
        action_name: str,
    ) -> float:
        """Score body alignment based on torso tilt and symmetry."""
        torso_tilt = joint_angles.get("torso_tilt", 0.0)

        # Torso alignment score
        if torso_tilt < 10.0:
            torso_score = 100.0
        elif torso_tilt < 20.0:
            torso_score = 80.0
        elif torso_tilt < 35.0:
            torso_score = 60.0
        else:
            torso_score = 30.0

        # Symmetry: compare left vs right angles
        left_knee = joint_angles.get("left_knee", 0.0)
        right_knee = joint_angles.get("right_knee", 0.0)
        left_elbow = joint_angles.get("left_elbow", 0.0)
        right_elbow = joint_angles.get("right_elbow", 0.0)

        asymmetry = 0.0
        if left_knee > 0 and right_knee > 0:
            asymmetry += abs(left_knee - right_knee)
        if left_elbow > 0 and right_elbow > 0:
            asymmetry += abs(left_elbow - right_elbow)

        symmetry_score = max(0.0, 100.0 - asymmetry * 2)

        return (torso_score * 0.5 + symmetry_score * 0.5)

    def _score_amplitude(
        self,
        joint_angles: dict[str, float],
        action_name: str,
    ) -> float:
        """Score movement amplitude (range of motion)."""
        ranges = ACTION_ANGLE_RANGES.get(action_name, {})
        if not ranges:
            return 50.0  # default

        scores: list[float] = []
        for key, (min_val, max_val) in ranges.items():
            angle = joint_angles.get(key, 0.0)
            if angle == 0.0:
                # Undetected: neutral score, don't penalize harshly
                scores.append(50.0)
                continue

            expected_range = max_val - min_val
            if min_val <= angle <= max_val:
                scores.append(100.0)
            elif angle < min_val:
                ratio = (min_val - angle) / expected_range if expected_range > 0 else 0
                scores.append(max(0.0, (1.0 - ratio) * 100.0))
            else:
                ratio = (angle - max_val) / expected_range if expected_range > 0 else 0
                scores.append(max(0.0, (1.0 - ratio) * 100.0))

        return sum(scores) / len(scores) if scores else 50.0

    def _collect_errors(
        self,
        ranges: dict[str, tuple[float, float]],
        joint_angles: dict[str, float],
    ) -> list[str]:
        """Collect human-readable error tags."""
        errors = []

        for key, (min_val, max_val) in ranges.items():
            angle = joint_angles.get(key, 0.0)
            if angle == 0.0:
                errors.append(f"{key}_not_detected")
            elif angle < min_val:
                errors.append(f"{key}_too_small")
            elif angle > max_val:
                errors.append(f"{key}_too_large")

        torso = joint_angles.get("torso_tilt", 0.0)
        if torso > 30.0:
            errors.append("excessive_lean")

        return errors
