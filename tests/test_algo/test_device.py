"""Tests for device detection."""

import pytest


def _torch_available():
    try:
        import torch  # noqa: F401
        return True
    except ModuleNotFoundError:
        return False


@pytest.mark.skipif(
    not _torch_available(),
    reason="torch not installed",
)
def test_get_device_auto():
    from algo.utils.device import get_device
    device = get_device("auto")
    assert device in ("cuda", "mps", "cpu")


@pytest.mark.skipif(
    not _torch_available(),
    reason="torch not installed",
)
def test_get_device_force_cpu():
    from algo.utils.device import get_device
    device = get_device("cpu")
    assert device == "cpu"


@pytest.mark.skipif(
    not _torch_available(),
    reason="torch not installed",
)
def test_is_functions_return_bool():
    from algo.utils.device import is_cuda_available, is_mps_available
    assert isinstance(is_cuda_available(), bool)
    assert isinstance(is_mps_available(), bool)
