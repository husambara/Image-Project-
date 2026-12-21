import numpy as np


def histogram_equalization(image: np.ndarray) -> np.ndarray:
    """Equalize an 8-bit grayscale image using its CDF, without OpenCV."""
    if image.ndim != 2 or image.dtype != np.uint8 or image.size == 0:
        raise ValueError("Expected a nonempty uint8 grayscale image.")
    counts = np.bincount(image.ravel(), minlength=256)
    cdf = counts.cumsum()
    first = cdf[counts > 0][0]
    if first == image.size:
        return image.copy()
    mapping = np.rint((cdf - first) * 255.0 / (image.size - first))
    mapping = np.clip(mapping, 0, 255).astype(np.uint8)
    return mapping[image]
