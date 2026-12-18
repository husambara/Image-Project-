import numpy as np


def intensity_range(image: np.ndarray) -> dict[str, int]:
    return {"minimum": int(image.min()), "maximum": int(image.max())}
