import numpy as np


def histogram(image: np.ndarray) -> np.ndarray:
    """Count each of the 256 grayscale intensities."""
    return np.bincount(image.ravel(), minlength=256)
