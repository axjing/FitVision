"""Sliding window buffer for temporal action recognition."""

from __future__ import annotations

from collections import deque

import numpy as np

from algo.config import AlgoConfig
from algo.types import KeypointsArray


class SlidingWindow:
    """FIFO buffer of keypoint frames with configurable size and stride.

    The window collects keypoint frames and signals when enough data
    has accumulated to run action recognition.
    """

    def __init__(self, config: AlgoConfig | None = None) -> None:
        self.config = config or AlgoConfig()
        self._buffer: deque[tuple[int, KeypointsArray]] = deque()
        self._last_emit_frame = -1

    @property
    def size(self) -> int:
        return self.config.window_size

    @property
    def stride(self) -> int:
        return self.config.window_stride

    def push(self, frame_index: int, keypoints: KeypointsArray) -> None:
        """Add a new keypoint frame to the window.

        Args:
            frame_index: Current frame number.
            keypoints: (17, 3) keypoint array.
        """
        self._buffer.append((frame_index, keypoints))

        # Prune old frames beyond window size
        while len(self._buffer) > self.size + self.stride:
            self._buffer.popleft()

    def is_ready(self) -> bool:
        """Check if window has enough frames for recognition."""
        if len(self._buffer) < self.size:
            return False

        # Check stride: only emit every N frames
        latest_frame = self._buffer[-1][0]
        if self._last_emit_frame >= 0 and latest_frame - self._last_emit_frame < self.stride:
            return False

        return True

    def get_sequence(self) -> np.ndarray:
        """Get the latest window_size frames as a numpy array.

        Returns:
            (window_size, 17, 3) keypoint array.
        """
        frames = list(self._buffer)
        sequence = np.array([kp for _, kp in frames[-self.size:]], dtype=np.float32)

        # Pad if we have fewer than window_size frames
        if len(sequence) < self.size:
            pad = np.zeros((self.size - len(sequence), 17, 3), dtype=np.float32)
            sequence = np.concatenate([pad, sequence], axis=0)

        return sequence

    def emit(self) -> None:
        """Mark that the current window has been consumed."""
        if self._buffer:
            self._last_emit_frame = self._buffer[-1][0]

    def reset(self) -> None:
        """Clear the window buffer."""
        self._buffer.clear()
        self._last_emit_frame = -1


def vote_fusion(
    predictions: list[dict[str, float]],
) -> tuple[str, float]:
    """Fuse multiple action predictions via majority vote.

    Args:
        predictions: List of {action_name: confidence} dicts.

    Returns:
        (action_name, avg_confidence) of the winning action.
    """
    if not predictions:
        return ("unknown", 0.0)

    # Accumulate votes
    votes: dict[str, list[float]] = {}
    for pred in predictions:
        for action, conf in pred.items():
            votes.setdefault(action, []).append(conf)

    # Find action with most votes (highest average confidence as tiebreaker)
    best_action = "unknown"
    best_score = 0.0

    for action, confs in votes.items():
        score = len(confs) * np.mean(confs)
        if score > best_score:
            best_score = score
            best_action = action

    avg_conf = float(np.mean(votes.get(best_action, [0.0])))
    return best_action, avg_conf
