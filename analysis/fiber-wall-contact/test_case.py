import unittest
from run_case import settings


class MatchedCase(unittest.TestCase):
    def test_position_and_run_length_are_matched(self):
        wide = settings(5, 51, 1024, 4)
        tight = settings(1.5, 51, 2048, 4)
        for cfg in (wide, tight):
            gap = cfg["conditions.gap_m"][0]
            self.assertAlmostEqual(cfg["shared.channel.inner_radius_m"] + gap / 2, 0.0065)
            self.assertAlmostEqual((cfg["shared.numerics.total_time_s"] - cfg["shared.numerics.time_step_s"]) * 3.5, 4)
        self.assertAlmostEqual(wide["shared.numerics.time_step_s"], 2 * tight["shared.numerics.time_step_s"])

    def test_bad_gap(self):
        for gap in (0.9, 13.0):
            with self.assertRaises(ValueError):
                settings(gap, 51, 1024, 4)
