"""YOLO11-Pose pose estimation via Ultralytics."""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

from algo.pose.base import PoseEstimator
from algo.types import COCO_KEYPOINT_COUNT, DetectionResult
from algo.utils.device import get_device


class UltralyticsPoseEstimator(PoseEstimator):
    """YOLO11s-Pose / YOLO11m-Pose via ultralytics.

    Supports model sizes "s" and "m". Weights are auto-downloaded
    by Ultralytics on first use.
    """

    MODEL_MAP = {
        "yolo11s": "yolo11s-pose.pt",
        "yolo11m": "yolo11m-pose.pt",
    }

    def __init__(
        self,
        model_size: str = "yolo11s",
        model_path: str | None = None,
        device: str = "auto",
        conf_threshold: float = 0.5,
    ) -> None:
        super().__init__(model_path, device)
        self.model_size = model_size
        self.conf_threshold = conf_threshold
        self._model = None

    def _load_model(self) -> None:
        from ultralytics import YOLO  # type: ignore[import-not-found]

        device = get_device(self.device)
        if self.model_path:
            model_name = self.model_path
        else:
            model_name = self.MODEL_MAP.get(self.model_size, "yolo11s-pose.pt")

        self._model = YOLO(model_name)

        # Warm up
        import torch

        dtype = torch.float16 if device == "cuda" else torch.float32
        dummy = torch.zeros((1, 3, 640, 640), dtype=dtype)
        if device == "cuda":
            dummy = dummy.to("cuda")
        self.model.model(dummy)

    @property
    def model(self) -> Any:
        if self._model is None:
            self._load_model()
        return self._model

    def predict(self, image: npt.NDArray[np.uint8]) -> DetectionResult:
        """Run YOLO11-Pose on a single image.

        Args:
            image: BGR image (H, W, 3) from OpenCV.

        Returns:
            DetectionResult with the largest detected person's keypoints.
        """
        results = self.model(
            image,
            verbose=False,
            conf=self.conf_threshold,
            device=get_device(self.device),
        )

        r = results[0]
        has_no_keypoints = (
            r.keypoints is None
            or r.keypoints.data is None
            or len(r.keypoints.data) == 0
        )
        if has_no_keypoints:
            # No person detected — return empty keypoints
            return DetectionResult(
                keypoints=np.zeros((COCO_KEYPOINT_COUNT, 3), dtype=np.float32),
                bbox=(0, 0, 0, 0),
                detection_confidence=0.0,
                person_count=0,
            )

        kpts = r.keypoints.data  # (N, 17, 3)
        boxes = r.boxes  # may be None for pose-only mode

        # Select the person with the largest bbox (most prominent person)
        best_idx = 0
        best_area = 0
        person_count = len(kpts)

        for i in range(person_count):
            if boxes is not None:
                box = boxes.xyxy[i].cpu().numpy()
                area = (box[2] - box[0]) * (box[3] - box[1])
            else:
                x_vals = kpts[i, :, 0].cpu().numpy()
                y_vals = kpts[i, :, 1].cpu().numpy()
                valid = kpts[i, :, 2] > 0.3
                if valid.any():
                    area = float(
                        (x_vals[valid].max() - x_vals[valid].min())
                        * (y_vals[valid].max() - y_vals[valid].min())
                    )
                else:
                    area = 0

            if area > best_area:
                best_area = area
                best_idx = i

        best_kpts = kpts[best_idx].cpu().numpy()  # (17, 3)
        best_kpts = best_kpts.astype(np.float32)

        if boxes is not None:
            box = boxes.xyxy[best_idx].cpu().numpy().astype(int)
            bbox = (int(box[0]), int(box[1]), int(box[2]), int(box[3]))
            det_conf = float(boxes.conf[best_idx]) if hasattr(boxes, "conf") else 1.0
        else:
            valid = best_kpts[:, 2] > 0.3
            if valid.any():
                x_min = int(best_kpts[valid, 0].min())
                y_min = int(best_kpts[valid, 1].min())
                x_max = int(best_kpts[valid, 0].max())
                y_max = int(best_kpts[valid, 1].max())
                bbox = (x_min, y_min, x_max, y_max)
            else:
                bbox = (0, 0, 0, 0)
            det_conf = float(best_kpts[:, 2].mean())

        return DetectionResult(
            keypoints=best_kpts,
            bbox=bbox,
            detection_confidence=det_conf,
            person_count=person_count,
        )

    def release(self) -> None:
        import torch

        if self._model is not None and get_device(self.device) == "cuda":
            torch.cuda.empty_cache()
        self._model = None
