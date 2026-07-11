"""Pose estimator factory and registry."""

from __future__ import annotations

from typing import Any

from algo.config import AlgoConfig
from algo.pose.base import PoseEstimator

_REGISTRY: dict[str, type[PoseEstimator] | None] = {}


def register(name: str, cls: type[PoseEstimator] | None) -> None:
    """Register a pose estimator class."""
    _REGISTRY[name] = cls


def create_pose_estimator(
    model_name: str = "yolo11s",
    config: AlgoConfig | None = None,
    **kwargs: Any,
) -> PoseEstimator:
    """Create a pose estimator by name.

    Args:
        model_name: One of "yolo11s", "yolo11m", "vitpose".
        config: Algorithm configuration. Uses default if not provided.
        **kwargs: Additional arguments passed to the estimator constructor.

    Returns:
        Initialized PoseEstimator instance.

    Raises:
        ValueError: If model_name is not registered.
    """
    cfg = config or AlgoConfig()

    if model_name in ("yolo11s", "yolo11m"):
        from algo.pose.yolo11 import UltralyticsPoseEstimator

        return UltralyticsPoseEstimator(
            model_size=model_name,
            device=cfg.device,
            conf_threshold=cfg.pose_conf_threshold,
            **kwargs,
        )

    if model_name == "vitpose":
        from algo.pose.vitpose import ViTPoseEstimator

        detector = kwargs.pop("detector", None)
        return ViTPoseEstimator(
            device=cfg.device,
            detector=detector,
            **kwargs,
        )

    available = list(_REGISTRY.keys())
    raise ValueError(f"Unknown pose model: {model_name}. Available: {available}")


# Register built-in estimators
register("yolo11s", None)  # handled directly in create_pose_estimator
register("yolo11m", None)
register("vitpose", None)
