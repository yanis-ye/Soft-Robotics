import unittest
import numpy as np
from verify_loads import loads_from_nodes


class LoadCheck(unittest.TestCase):
    def test_three_nodes_on_opposite_walls(self):
        points = np.zeros((1, 3, 3))
        points[0, :, 1] = [2.85, 1.5, 2.8]
        outer, inner = loads_from_nodes(points, 1, 3, 0.25, 0.3, 10, 2)
        # At-rest Voronoi weights are 0.5, 1, 0.5.
        self.assertAlmostEqual(outer[0], (0.4+0.35)*5)
        self.assertAlmostEqual(inner[0], 0.05*10)
