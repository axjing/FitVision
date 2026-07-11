"""Device detection utilities."""

from __future__ import annotations

from typing import Any


def get_device(device: str = "auto") -> str:
    """Detect the best available device.

    Args:
        device: "auto" for automatic detection, or force "cuda"/"mps"/"cpu".

    Returns:
        Device string: "cuda", "mps", or "cpu".
    """
    if device != "auto":
        return device

    import torch

    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def get_device_info(device_str: str | None = None) -> dict[str, Any]:
    """Get information about the current device.

    Args:
        device_str: Device string from get_device().

    Returns:
        Dictionary with device name, FP16 support, and memory info.
    """
    import torch

    device = device_str or get_device()
    info: dict[str, Any] = {
        "device": device,
        "supports_fp16": False,
        "memory_info": None,
    }

    if device == "cuda" and torch.cuda.is_available():
        info["device_name"] = torch.cuda.get_device_name(0)
        info["supports_fp16"] = True
        info["memory_info"] = {
            "total_gb": torch.cuda.get_device_properties(0).total_memory / 1e9,
            "allocated_gb": torch.cuda.memory_allocated(0) / 1e9,
            "max_allocated_gb": torch.cuda.max_memory_allocated(0) / 1e9,
        }
    elif device == "mps":
        info["device_name"] = "Apple Metal Performance Shaders"
        # MPS supports FP16 on M1/M2/M3
        info["supports_fp16"] = True

    return info


def is_cuda_available() -> bool:
    import torch

    return torch.cuda.is_available()


def is_mps_available() -> bool:
    import torch

    return hasattr(torch.backends, "mps") and torch.backends.mps.is_available()
