import math

import numpy as np


def gamma_transform(image: np.ndarray, gamma: float) -> np.ndarray:
    """Apply 255 * (input / 255) ** gamma to an 8-bit grayscale image."""
    if not math.isfinite(gamma) or gamma <= 0:
        raise ValueError("Gamma must be finite and greater than zero.")
    levels = np.arange(256, dtype=np.float64) / 255.0
    lookup = np.rint(255.0 * levels**gamma).astype(np.uint8)
    return lookup[image]
