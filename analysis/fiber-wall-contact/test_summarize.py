import unittest
import numpy as np
from summarize import cycle_metrics


class TestMetrics(unittest.TestCase):
    def test_crossing_is_interpolated_separately_from_activation(self):
        t = np.array([0.0, 0.6, 1.2, 1.8, 2.4])
        trace = dict(t=t, relativeDisp=0.002*t, massCx=0.003*t,
                     minOuterGapM=0.001*(1.5-t), minInnerGapM=0.002+0*t,
                     outerNormalN=np.maximum(0.0, t-0.5), innerNormalN=0*t)
        first, second = cycle_metrics(trace, 1.0, 0.001)
        self.assertAlmostEqual(first['relative_displacement_m'], 0.002)
        self.assertAlmostEqual(second['lab_displacement_m'], 0.003)
        self.assertAlmostEqual(first['load_band_fraction'], 0.5)
        self.assertAlmostEqual(second['geometric_contact_fraction'], 0.5)
        self.assertAlmostEqual(second['peak_outer_normal_N'], 1.5)
        self.assertAlmostEqual(second['peak_inner_normal_N'], 0.0)

    def test_contact_can_transfer_between_walls_in_one_step(self):
        t = np.array([0.0, 1.0])
        trace = dict(t=t, relativeDisp=t*0, massCx=t*0, minOuterGapM=t-0.2,
                     minInnerGapM=0.8-t, outerNormalN=1-t, innerNormalN=t)
        row, = cycle_metrics(trace, 1.0, 0.1)
        self.assertAlmostEqual(row['geometric_contact_fraction'], 0.4)
        self.assertAlmostEqual(row['load_band_fraction'], 0.6)
        for side in ('outer', 'inner'):
            self.assertAlmostEqual(row[side+'_geometric_fraction'], 0.2)
            self.assertAlmostEqual(row[side+'_band_fraction'], 0.3)
        trace['minInnerGapM'] = np.ones_like(t)
        one_wall, = cycle_metrics(trace, 1.0, 0.1)
        self.assertAlmostEqual(one_wall['outer_geometric_fraction'], 0.2)
        self.assertEqual(one_wall['inner_geometric_fraction'], 0.0)

if __name__ == '__main__':
    unittest.main()
