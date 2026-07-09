"""Exercise counting via peak detection."""

from __future__ import annotations

from collections import defaultdict

from algo.config import AlgoConfig
from algo.types import CountResult

# Default counting parameters per action
# Format: {action_name: {"key": joint_angle_key, "min": min_angle, "max": max_angle}}
COUNTING_PARAMS: dict[str, dict[str, float]] = {
    "squat": {
        "key": "left_knee",
        "min": 60.0,   # deep squat
        "max": 160.0,  # standing
        "secondary_key": "right_knee",
    },
    "lunge": {
        "key": "left_knee",
        "min": 60.0,
        "max": 160.0,
        "secondary_key": "right_knee",
    },
    "pushup": {
        "key": "left_elbow",
        "min": 30.0,   # bottom position
        "max": 160.0,  # arms extended
        "secondary_key": "right_elbow",
    },
    "situp": {
        "key": "left_hip",
        "min": 40.0,
        "max": 150.0,
        "secondary_key": "right_hip",
    },
    "deadlift": {
        "key": "left_hip",
        "min": 50.0,
        "max": 170.0,
        "secondary_key": "right_hip",
    },
    "overhead_press": {
        "key": "left_elbow",
        "min": 30.0,
        "max": 170.0,
        "secondary_key": "right_elbow",
    },
    "barbell_row": {
        "key": "left_elbow",
        "min": 40.0,
        "max": 140.0,
        "secondary_key": "right_elbow",
    },
    "lateral_raise": {
        "key": "left_elbow",
        "min": 30.0,
        "max": 170.0,
        "secondary_key": "right_elbow",
    },
    "glute_bridge": {
        "key": "left_hip",
        "min": 120.0,
        "max": 175.0,
        "secondary_key": "right_hip",
    },
    "pullup": {
        "key": "left_elbow",
        "min": 30.0,
        "max": 170.0,
        "secondary_key": "right_elbow",
    },
    "burpee": {
        "key": "left_knee",
        "min": 50.0,
        "max": 170.0,
        "secondary_key": "right_knee",
    },
}


class ExerciseCounter:
    """Counts exercise repetitions using peak detection on joint angles.

    Tracks angle history per action and triggers a count when a full
    rep cycle is detected (extension -> flexion -> extension or vice versa).
    """

    def __init__(self, config: AlgoConfig | None = None) -> None:
        self.config = config or AlgoConfig()
        self._angle_history: dict[str, list[float]] = defaultdict(list)
        self._counts: dict[str, int] = defaultdict(int)
        self._last_rep_frame: dict[str, int] = defaultdict(lambda: -999)
        self._last_phase: dict[str, str] = {}  # "up" or "down"

    def update(
        self,
        action_name: str,
        joint_angles: dict[str, float],
        frame_index: int,
    ) -> CountResult:
        """Update counter with new angle data.

        Args:
            action_name: Current detected action.
            joint_angles: Joint angles from angles.py.
            frame_index: Current frame number.

        Returns:
            CountResult with current count and angles.
        """
        params = COUNTING_PARAMS.get(action_name)
        if params is None:
            return CountResult(
                action_name=action_name,
                count=self._counts.get(action_name, 0),
                current_angle=joint_angles,
            )

        angle_key = params["key"]
        min_angle = params["min"]
        max_angle = params["max"]
        min_distance = self.config.min_rep_distance

        angle = joint_angles.get(angle_key, 0.0)
        self._angle_history[action_name].append(angle)

        # Need enough history to detect a cycle
        history = self._angle_history[action_name]
        if len(history) < min_distance:
            return CountResult(
                action_name=action_name,
                count=self._counts.get(action_name, 0),
                current_angle=joint_angles,
            )

        # Check for rep completion via angle threshold crossing
        prev_phase = self._last_phase.get(action_name, "neutral")
        frames_since_last = frame_index - self._last_rep_frame.get(
            action_name, -999
        )

        is_rep_complete = (
            angle > max_angle
            and prev_phase == "down"
            and frames_since_last >= min_distance
        )
        if is_rep_complete:
            # Completed a rep: went down and now back up
            self._counts[action_name] += 1
            self._last_rep_frame[action_name] = frame_index
            self._last_phase[action_name] = "up"
        elif angle < min_angle:
            self._last_phase[action_name] = "down"
        elif angle > max_angle:
            self._last_phase[action_name] = "up"

        return CountResult(
            action_name=action_name,
            count=self._counts[action_name],
            current_angle=joint_angles,
        )

    def get_count(self, action_name: str) -> int:
        return self._counts.get(action_name, 0)

    def reset(self, action_name: str | None = None) -> None:
        """Reset counter for specific action or all actions."""
        if action_name:
            self._angle_history.pop(action_name, None)
            self._counts.pop(action_name, None)
            self._last_rep_frame.pop(action_name, None)
            self._last_phase.pop(action_name, None)
        else:
            self._angle_history.clear()
            self._counts.clear()
            self._last_rep_frame.clear()
            self._last_phase.clear()
