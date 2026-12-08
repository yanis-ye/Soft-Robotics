import io
import unittest

from geometry import diagnose, read_diagnostics, read_nodes
from audit_onset import split_thresholds


class FreeEnvelopeTests(unittest.TestCase):
    def test_threshold_windows_and_endpoint_assignment(self):
        frames = [(0., .0065, .0065), (.5, .0065, .0070), (1., .0065, .0075),
                  (1.5, .0055, .0065), (2., .0065, .0065), (2.5, .0065, .0065),
                  (3., .0065, .0065), (3.5, .0065, .0065), (4., .0065, .0065)]
        first, later = split_thresholds(frames, .0065, .0005, .00005, 2)
        self.assertEqual(first[1], "outer")
        self.assertEqual(later[1], "inner")
        self.assertAlmostEqual(first[0], 3.1)
        self.assertAlmostEqual(later[0], 3.1)

    def test_straight_centered_rod_and_exact_boundary(self):
        result = diagnose([(0, .0065, .0065), (.01, .0065, .0065)],
                          .0065, .0005, .00005, .005, [.001, .0011, .002], .01)
        self.assertAlmostEqual(result["physical_half_gap_threshold_mm"], .5)
        self.assertAlmostEqual(result["activation_half_gap_threshold_mm"], .55)
        self.assertEqual(result["limiting_wall"], "both")
        self.assertEqual([p["first_activation_wall"] for p in result["predictions"]],
                         ["both", None, None])

    def test_cylindrical_distance_uses_both_transverse_coordinates(self):
        trajectory = "0 0 0 -0.0065\n0 .1 0 -.0065\n.1 0 0 -.0065\n.1 .1 .003 -.0065\n"
        frames = list(read_nodes(io.StringIO(trajectory), 2))
        result = diagnose(frames, .0065, .0005, .00005, .005, [.002, .003], .1)
        self.assertEqual(result["limiting_wall"], "outer")
        self.assertAlmostEqual(result["activation_half_gap_threshold_mm"], 7.1589105316-6.5+.55)
        self.assertEqual(result["predictions"][0]["first_activation_time_s"], .1)
        self.assertIsNone(result["predictions"][1]["first_activation_time_s"])

    def test_simder_first_output_is_after_first_step(self):
        dump = ".1 0 0 -.0065\n.1 .1 .003 -.0065\n"
        frames = read_nodes(io.StringIO(dump), 2, centered_initial_radius=.0065)
        result = diagnose(frames, .0065, .0005, .00005, .005, [.002], .1)
        self.assertEqual(result["frames"], 2)
        self.assertEqual(result["predictions"][0]["first_activation_time_s"], .1)

    def test_inner_excursion_and_diagnostics_inverse(self):
        trajectory = "# t minInnerGapM minOuterGapM\n0 .002 .002\n.01 .001 .002\n"
        frames = list(read_diagnostics(io.StringIO(trajectory), .0065, .005, .0005))
        result = diagnose(frames, .0065, .0005, .00005, .005, [.003], .01)
        self.assertEqual(result["limiting_wall"], "inner")
        self.assertAlmostEqual(result["activation_half_gap_threshold_mm"], 1.55)
        self.assertEqual(result["predictions"][0]["first_activation_wall"], "inner")

    def test_rejects_contacted_reference_and_undersampled_claim(self):
        with self.assertRaisesRegex(ValueError, "reference"):
            diagnose([(0, .0065, .0065), (.1, .0065, .009)], .0065, .0005,
                     .00005, .005, [], .1)
        with self.assertRaisesRegex(ValueError, "step"):
            diagnose([(0, .0065, .0065), (.2, .0065, .0065)], .0065, .0005,
                     .00005, .005, [], .1)
        with self.assertRaisesRegex(ValueError, "vertices"):
            list(read_nodes(io.StringIO("0 0 0 .0065\n"), 2))


if __name__ == "__main__":
    unittest.main()
