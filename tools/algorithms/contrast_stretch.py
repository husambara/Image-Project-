import numpy as np


def contrast_stretch(image: np.ndarray) -> np.ndarray:
    """Map the observed intensity range to 0–255 for an 8-bit grayscale image."""
    minimum, maximum = int(image.min()), int(image.max())
    if minimum == maximum:
        return image.copy()
    stretched = (image.astype(np.float64) - minimum) * 255.0 / (maximum - minimum)
    return np.rint(stretched).astype(np.uint8)
