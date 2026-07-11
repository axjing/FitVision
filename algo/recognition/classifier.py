"""Rule-based exercise classifier (Phase 1).

This module implements a simple rule-based classifier that identifies
exercise types from joint angles and movement patterns. It serves as a
placeholder until a trained ST-GCN or similar model is available.

The classifier looks for characteristic patterns:
- Squat: periodic knee angle changes + upright torso
- Pushup: periodic elbow angle changes + horizontal torso
- Jumping jack: simultaneous arm/leg abduction
- Plank: stable torso-leg alignment over time
- etc.
"""

from __future__ import annotations

from collections import deque

import numpy as np
import numpy.typing as npt

from algo.recognition.base import ActionRecognizer
from algo.types import ActionPrediction

# Supported actions
KNOWN_ACTIONS = [
    "squat",
    "lunge",
    "pushup",
    "plank",
    "jumping_jack",
    "high_knees",
    "burpee",
    "situp",
    "deadlift",
    "overhead_press",
    "barbell_row",
    "lateral_raise",
    "glute_bridge",
    "mountain_climber",
    "pullup",
    "rest",
    "unknown",
]


class RuleBasedClassifier(ActionRecognizer):
    """Simple rule-based exercise classifier.

    Uses joint angle thresholds and movement patterns to identify actions.
    Designed for the initial development phase before ML model training.
    """

    def __init__(self, history_size: int = 30) -> None:
        self._history: deque[dict[str, float]] = deque(maxlen=history_size)

    def update(self, joint_angles: dict[str, float]) -> None:
        """Add a new frame of joint angles to the history.

        Args:
            joint_angles: Joint angles from algo.scoring.angles.
        """
        self._history.append(dict(joint_angles))

    def classify(self) -> tuple[str, float]:
        """Classify the current action based on recent angle history.

        Returns:
            (action_name, confidence) tuple.
        """
        if len(self._history) < 10:
            return "unknown", 0.0

        angles = self._history[-1]
        recent = list(self._history)[-20:]

        scores: dict[str, float] = {}

        # Squat: knee angle oscillates between ~70 and ~170
        knee_angles = [a.get("left_knee", 0) + a.get("right_knee", 0) for a in recent]
        knee_angles = [a for a in knee_angles if a > 0]
        if knee_angles:
            knee_range = max(knee_angles) - min(knee_angles)
            knee_avg = np.mean(knee_angles)
            torso = angles.get("torso_tilt", 0)
            if knee_range > 60 and 80 < knee_avg < 150 and torso < 30:
                scores["squat"] = min(1.0, knee_range / 100.0)

        # Pushup: elbow angle oscillates + horizontal torso
        elbow_angles = [
            a.get("left_elbow", 0) + a.get("right_elbow", 0) for a in recent
        ]
        elbow_angles = [a for a in elbow_angles if a > 0]
        if elbow_angles:
            elbow_range = max(elbow_angles) - min(elbow_angles)
            elbow_avg = np.mean(elbow_angles)
            if elbow_range > 60 and elbow_avg < 120:
                scores["pushup"] = min(1.0, elbow_range / 100.0)

        # Plank: stable posture, low joint angle variance
        if knee_angles and elbow_angles:
            knee_var = np.var(knee_angles[-10:]) if len(knee_angles) >= 10 else 999
            elbow_var = np.var(elbow_angles[-10:]) if len(elbow_angles) >= 10 else 999
            if knee_var < 50 and elbow_var < 50:
                scores["plank"] = min(1.0, 1.0 - float(knee_var + elbow_var) / 200.0)

        # Deadlift: hip angle oscillates, torso tilts forward
        hip_angles = [a.get("left_hip", 0) + a.get("right_hip", 0) for a in recent]
        hip_angles = [a for a in hip_angles if a > 0]
        if hip_angles:
            hip_range = max(hip_angles) - min(hip_angles)
            torso_angles = [a.get("torso_tilt", 0) for a in recent]
            torso_max = max(torso_angles) if torso_angles else 0
            if hip_range > 50 and 15 < torso_max < 60:
                scores["deadlift"] = min(1.0, hip_range / 90.0)

        # Overhead press: elbows extend upward
        if elbow_angles:
            elbow_max = max(elbow_angles)
            if elbow_max > 160 and np.mean(elbow_angles[-10:]) > 140:
                scores["overhead_press"] = min(1.0, elbow_max / 180.0)

        # Rest: low movement, all angles stable and near standing
        if len(recent) >= 10:
            all_vars = []
            angle_keys = [
                "left_knee",
                "right_knee",
                "left_elbow",
                "right_elbow",
                "left_hip",
                "right_hip",
            ]
            for key in angle_keys:
                vals = [a.get(key, 0) for a in recent[-10:] if a.get(key, 0) > 0]
                if vals:
                    all_vars.append(np.var(vals))
            if all_vars and np.mean(all_vars) < 30:
                scores["rest"] = min(1.0, 1.0 - np.mean(all_vars) / 30.0)

        if not scores:
            return "unknown", 0.0

        best = max(scores, key=lambda k: scores[k])
        return best, scores[best]

    def predict(self, keypoint_sequence: npt.NDArray[np.float32]) -> ActionPrediction:
        """Predict action from a keypoint sequence (implements ActionRecognizer).

        Args:
            keypoint_sequence: (window_size, 17, 3) array.

        Returns:
            ActionPrediction.
        """
        from algo.scoring.angles import compute_joint_angles

        for i in range(keypoint_sequence.shape[0]):
            angles = compute_joint_angles(keypoint_sequence[i])
            self.update(angles)

        action, confidence = self.classify()
        return ActionPrediction(
            action_name=action,
            confidence=confidence,
            frame_start=0,
            frame_end=keypoint_sequence.shape[0],
            state="active" if confidence > 0.5 else "uncertain",
        )

    def release(self) -> None:
        self._history.clear()
