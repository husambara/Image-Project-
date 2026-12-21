import numpy as np


def pixel_neighborhood(image: np.ndarray, row: int, column: int) -> dict:
    """Return the clipped 3x3 neighborhood and in-bounds N4/N8 coordinates.

    Coordinates are zero-based (row, column). No padding is introduced.
    The center pixel is excluded from both adjacency lists.
    """
    height, width = image.shape
    if not (0 <= row < height and 0 <= column < width):
        raise ValueError("Pixel coordinates must be inside the image.")
    def entries(offsets):
        return [
            {"row": row + dr, "column": column + dc,
             "value": int(image[row + dr, column + dc])}
            for dr, dc in offsets
            if 0 <= row + dr < height and 0 <= column + dc < width
        ]
    top, left = max(0, row - 1), max(0, column - 1)
    return {
        "center": {"row": row, "column": column, "value": int(image[row, column])},
        "window_origin": {"row": top, "column": left},
        "window": image[top:min(height, row + 2), left:min(width, column + 2)].tolist(),
        "neighbors_4": entries([(-1, 0), (0, -1), (0, 1), (1, 0)]),
        "neighbors_8": entries([(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                                if (dr, dc) != (0, 0)]),
    }



def intensity_adjacency(image: np.ndarray, row: int, column: int, values) -> dict:
    """4-/8-adjacency with membership in a chosen intensity set V."""
    v = set(int(x) for x in values)
    neighborhood = pixel_neighborhood(image, row, column)
    belongs = neighborhood["center"]["value"] in v
    return {
        "allowed_intensities": sorted(v),
        "adjacent_4": [p for p in neighborhood["neighbors_4"] if belongs and p["value"] in v],
        "adjacent_8": [p for p in neighborhood["neighbors_8"] if belongs and p["value"] in v],
    }
