import numpy as np

ILLUMINATION_MIN_FACTOR = 0.60
ILLUMINATION_MAX_FACTOR = 1.00


def uneven_illumination(image: np.ndarray) -> np.ndarray:
    factors = np.linspace(
        ILLUMINATION_MIN_FACTOR,
        ILLUMINATION_MAX_FACTOR,
        image.shape[1],
        dtype=np.float32,
    )
    output = image.astype(np.float32) * factors[np.newaxis, :]
    return np.clip(np.rint(output), 0, 255).astype(np.uint8)
