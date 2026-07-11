"""ViTPose-Base pose estimation via HuggingFace Transformers."""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt
from PIL import Image

from algo.pose.base import PoseEstimator
from algo.types import DetectionResult
from algo.utils.device import get_device


class ViTPoseEstimator(PoseEstimator):
    """ViTPose-Base via transformers.AutoModelForKeypointDetection.

    Requires a person detector first (e.g., YOLO11n for detection-only)
    to crop the person region before feeding to ViTPose.
    """

    MODEL_NAME = "facebook/vitpose-base"

    def __init__(
        self,
        model_path: str | None = None,
        device: str = "auto",
        detector: PoseEstimator | None = None,
    ) -> None:
        super().__init__(model_path, device)
        self.detector = detector
        self._model = None
        self._processor = None

    def _load_model(self) -> None:
        from transformers import AutoImageProcessor, AutoModelForKeypointDetection

        model_name = self.model_path or self.MODEL_NAME
        device_str = get_device(self.device)

        self._processor = AutoImageProcessor.from_pretrained(model_name)  # type: ignore[no-untyped-call]
        self._model = AutoModelForKeypointDetection.from_pretrained(model_name)

        if device_str == "cuda":
            self._model.half().to("cuda")  # type: ignore[attr-defined]
        self._model.eval()  # type: ignore[attr-defined]

    @property
    def model(self) -> Any:
        if self._model is None:
            self._load_model()
        return self._model

    @property
    def processor(self) -> Any:
        if self._processor is None:
            self._load_model()
        return self._processor

    def predict(self, image: npt.NDArray[np.uint8]) -> DetectionResult:
        """Run ViTPose on a single image.

        If a detector is configured, it crops the person region first.
        Otherwise runs on the full image.

        Args:
            image: BGR image (H, W, 3) from OpenCV.

        Returns:
            DetectionResult with keypoints (17, 3).
        """
        import torch

        rgb = image[:, :, ::-1]  # BGR to RGB

        # Optional: crop person using detector
        bbox = (0, 0, rgb.shape[1], rgb.shape[0])
        if self.detector is not None:
            det_result = self.detector.predict(image)
            if det_result.person_count > 0:
                x1, y1, x2, y2 = det_result.bbox
                # Add margin
                margin = 20
                x1 = max(0, x1 - margin)
                y1 = max(0, y1 - margin)
                x2 = min(rgb.shape[1], x2 + margin)
                y2 = min(rgb.shape[0], y2 + margin)
                rgb = rgb[y1:y2, x1:x2]
                bbox = (x1, y1, x2, y2)

        pil_image = Image.fromarray(rgb)
        inputs = self.processor(images=pil_image, return_tensors="pt")

        device_str = get_device(self.device)
        if device_str == "cuda":
            inputs = {k: v.to("cuda") for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)

        # Decode keypoints from model output
        keypoints = self.processor.post_process_keypoint_detection(
            outputs, inputs["pixel_values"].shape
        )[0]  # (17, 3) or (17, 2) depending on model

        if keypoints.dim() == 2 and keypoints.shape[1] == 2:
            # Add default confidence
            conf = torch.ones((keypoints.shape[0], 1), dtype=torch.float32)
            keypoints = torch.cat([keypoints, conf], dim=1)

        kpts = keypoints.cpu().numpy().astype(np.float32)

        return DetectionResult(
            keypoints=kpts,
            bbox=bbox,
            detection_confidence=1.0,
            person_count=1,
        )

    def release(self) -> None:
        import torch

        if self._model is not None and get_device(self.device) == "cuda":
            torch.cuda.empty_cache()
        self._model = None
        self._processor = None
