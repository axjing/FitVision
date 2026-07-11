"""Image preprocessing utilities."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from PIL import Image


def bgr_to_rgb(frame: npt.NDArray[np.uint8]) -> npt.NDArray[np.uint8]:
    """Convert OpenCV BGR frame to RGB."""
    import cv2

    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).astype(np.uint8)


def resize_keep_aspect(
    image: npt.NDArray[np.uint8] | Image.Image,
    target_size: tuple[int, int] = (640, 640),
) -> tuple[Image.Image, tuple[float, float]]:
    """Resize image while keeping aspect ratio, pad to target_size.

    Returns the resized image and the scale factors (scale_x, scale_y).
    """
    if isinstance(image, np.ndarray):
        h, w = image.shape[:2]
        img_pil = Image.fromarray(image)
    else:
        w, h = image.size
        img_pil = image

    scale = min(target_size[0] / w, target_size[1] / h)
    new_w = int(w * scale)
    new_h = int(h * scale)

    img_resized = img_pil.resize((new_w, new_h), Image.BILINEAR)

    # Pad to target size
    padded = Image.new(img_pil.mode, target_size, (0, 0, 0))
    paste_x = (target_size[0] - new_w) // 2
    paste_y = (target_size[1] - new_h) // 2
    padded.paste(img_resized, (paste_x, paste_y))

    scale_x = scale
    scale_y = scale

    return padded, (scale_x, scale_y)


def normalize_image(
    image: Image.Image,
    mean: list[float] | None = None,
    std: list[float] | None = None,
) -> npt.NDArray[np.float32]:
    """Convert PIL image to normalized numpy array (C x H x W)."""
    if mean is None:
        mean = [0.485, 0.456, 0.406]
    if std is None:
        std = [0.229, 0.224, 0.225]

    arr = np.asarray(image, dtype=np.float32) / 255.0
    arr = (arr - np.array(mean)) / np.array(std)
    return arr.transpose(2, 0, 1)  # type: ignore[no-any-return]
