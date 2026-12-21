import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def check_size(size):
    if not isinstance(size, (int, np.integer)) or size < 1 or size % 2 == 0:
        raise ValueError("Kernel size must be a positive odd integer.")


def check_image(image):
    if image.ndim != 2 or image.size == 0 or not np.isfinite(image).all():
        raise ValueError("Expected a nonempty finite grayscale image.")


def convolve(image, kernel):
    """2D convolution with replicate padding. Return float64 before clipping."""
    check_image(image)
    kernel = np.asarray(kernel, dtype=np.float64)
    if kernel.ndim != 2 or kernel.shape[0] != kernel.shape[1]:
        raise ValueError("Expected a square kernel.")
    size = kernel.shape[0]
    check_size(size)
    if not np.isfinite(kernel).all():
        raise ValueError("Kernel must be finite.")
    pad = size // 2
    padded = np.pad(image.astype(np.float64), pad, mode="edge")
    windows = sliding_window_view(padded, (size, size))
    result = np.empty(image.shape, dtype=np.float64)
    # Work in row blocks to limit temporary memory; flip kernel for convolution.
    block = max(1, min(64, 2000000 // max(1, image.shape[1] * size * size)))
    for start in range(0, image.shape[0], block):
        result[start:start + block] = np.einsum(
            "ijkl,kl->ij", windows[start:start + block], kernel[::-1, ::-1])
    return result


def as_uint8(image):
    return np.clip(np.rint(image), 0, 255).astype(np.uint8)


def mean_kernel(size):
    check_size(size)
    return np.ones((size, size), dtype=np.float64) / (size * size)


def mean_filter(image, size=3):
    return convolve(image, mean_kernel(size))


def median_filter(image, size=3):
    check_image(image)
    check_size(size)
    padded = np.pad(image, size // 2, mode="edge")
    windows = sliding_window_view(padded, (size, size))
    result = np.empty(image.shape, dtype=np.float64)
    block = max(1, min(64, 2000000 // max(1, image.shape[1] * size * size)))
    for start in range(0, image.shape[0], block):
        result[start:start+block] = np.median(
            windows[start:start+block], axis=(-2, -1))
    return result


def gaussian_kernel(size, sigma):
    check_size(size)
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError("Sigma must be finite and positive.")
    coords = np.arange(size, dtype=np.float64) - size // 2
    x, y = np.meshgrid(coords, coords)
    weights = np.exp(-(x*x + y*y) / (2*sigma*sigma))
    return weights / weights.sum()


def gaussian_filter(image, size=3, sigma=0.8):
    return convolve(image, gaussian_kernel(size, sigma))
