"""Configuration for the algorithm engine."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
WEIGHTS_DIR = DATA_DIR / "weights"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


@dataclass
class AlgoConfig:
    """Algorithm engine configuration."""

    # Device
    device: str = "auto"  # "auto" | "cuda" | "mps" | "cpu"

    # Pose estimation
    pose_model: str = "yolo11s"  # "yolo11s" | "yolo11m" | "vitpose"
    pose_conf_threshold: float = 0.5
    input_width: int = 1280
    input_height: int = 720

    # Sliding window
    window_size: int = 32
    window_stride: int = 4

    # Smoothing
    smoothing_method: str = "kalman"  # "kalman" | "savgol"
    kalman_process_noise: float = 0.01
    kalman_measurement_noise: float = 0.1

    # Counting
    min_rep_distance: float = 15  # minimum frames between reps
    low_confidence_threshold: float = 0.3

    # Quality scoring weights (default, per-action overrides in templates)
    angle_weight: float = 0.4
    alignment_weight: float = 0.3
    amplitude_weight: float = 0.3

    # FP16
    use_fp16: bool = True

    # Weights directory override
    weights_dir: Path = WEIGHTS_DIR

    @classmethod
    def realtime(cls) -> AlgoConfig:
        """Configuration for real-time mode."""
        cfg = cls()
        cfg.pose_model = "yolo11s"
        cfg.use_fp16 = True
        cfg.input_width = 1280
        cfg.input_height = 720
        return cfg

    @classmethod
    def offline_high_precision(cls) -> AlgoConfig:
        """Configuration for offline high-precision mode."""
        cfg = cls()
        cfg.pose_model = "vitpose"
        cfg.use_fp16 = True
        cfg.input_width = 1920
        cfg.input_height = 1080
        return cfg


# Global default config instance (kept for backward compatibility; prefer AlgoConfig.realtime() or AlgoConfig.offline_high_precision())
default_config = AlgoConfig()
