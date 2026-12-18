import numpy as np

GAUSSIAN_SIGMA = 20.0


def gaussian_noise(image: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, GAUSSIAN_SIGMA, image.shape)
    return np.clip(np.rint(image.astype(np.float32) + noise), 0, 255).astype(np.uint8)
