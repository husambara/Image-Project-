"""Verify phase-three calculations against manually known matrices."""
import unittest
import numpy as np

from tools.algorithms.histogram import histogram
from tools.algorithms.intensity_range import intensity_range
from tools.algorithms.pixel_neighborhood import pixel_neighborhood


class ImageAnalysisChecks(unittest.TestCase):
    def test_histogram_and_range(self):
        image = np.array([[0, 1, 1], [2, 255, 0]], dtype=np.uint8)
        counts = histogram(image)
        expected = np.zeros(256, dtype=int)
        expected[[0, 1, 2, 255]] = [2, 2, 1, 1]
        np.testing.assert_array_equal(counts, expected)
        self.assertEqual(intensity_range(image), {"minimum": 0, "maximum": 255})

    def test_center_and_boundaries(self):
        image = np.arange(9, dtype=np.uint8).reshape(3, 3)
        center = pixel_neighborhood(image, 1, 1)
        self.assertEqual([p["value"] for p in center["neighbors_4"]], [1, 3, 5, 7])
        self.assertEqual([p["value"] for p in center["neighbors_8"]], [0, 1, 2, 3, 5, 6, 7, 8])
        corner = pixel_neighborhood(image, 0, 0)
        self.assertEqual(corner["window"], [[0, 1], [3, 4]])
        self.assertEqual([p["value"] for p in corner["neighbors_4"]], [1, 3])
        self.assertEqual([p["value"] for p in corner["neighbors_8"]], [1, 3, 4])
        edge = pixel_neighborhood(image, 0, 1)
        self.assertEqual(len(edge["neighbors_4"]), 3)
        self.assertEqual(len(edge["neighbors_8"]), 5)

    def test_constant_and_single_pixel(self):
        image = np.array([[73]], dtype=np.uint8)
        self.assertEqual(intensity_range(image), {"minimum": 73, "maximum": 73})
        self.assertEqual(int(histogram(image)[73]), 1)
        self.assertEqual(pixel_neighborhood(image, 0, 0)["neighbors_8"], [])
        with self.assertRaises(ValueError):
            pixel_neighborhood(image, -1, 0)


if __name__ == "__main__":
    unittest.main()
