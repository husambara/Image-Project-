import numpy as np

SALT_AND_PEPPER_FRACTION = 0.05


def salt_and_pepper(image: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    output = image.copy()
    selected = rng.random(image.shape) < SALT_AND_PEPPER_FRACTION
    salt = rng.random(image.shape) < 0.5
    output[selected & salt] = 255
    output[selected & ~salt] = 0
    return output
