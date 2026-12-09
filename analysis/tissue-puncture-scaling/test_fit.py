import unittest

import numpy as np
from scipy.stats import t

from fit import analyze


DIAMETERS = (7.5, 15, 25, 35, 50, 80, 100)
CONDITION = "in vivo; flat-polished tip"


def observations(alpha=10, beta=0, errors=(0,) * 7):
    return [
        dict(diameter_um=d, force_uN=alpha * d + beta * d**2 + e,
             force_sd_uN="", condition=CONDITION, source="formal; Fig. A")
        for d, e in zip(DIAMETERS, errors, strict=True)
    ]


class PreRegisteredFitTests(unittest.TestCase):
    def test_perfect_linear_series(self):
        result = analyze(observations())
        self.assertEqual(result["decision"], "支持")
        fit = result["fit"]
        self.assertEqual(fit["residual_df"], 5)
        self.assertAlmostEqual(fit["alpha"], 10)
        self.assertAlmostEqual(fit["q"], 0)
        np.testing.assert_allclose(fit["q_ci95"], [0, 0], atol=1e-12)

    def test_subset_cannot_decide_primary(self):
        rows = observations()
        rows[0]["condition"] = "ex vivo; flat-polished tip"
        rows[1]["source"] = "preprint; Fig. B"
        rows[2]["force_uN"] = ""
        result = analyze(rows, source="formal; Fig. A")
        self.assertEqual(result["decision"], "无法判断")
        self.assertEqual(result["fit"]["residual_df"], 2)
        self.assertEqual(result["fit"]["diameters_um"], [35, 50, 80, 100])
        self.assertIsNotNone(result["fit"]["q_ci95"])
        self.assertIsNone(analyze(rows)["fit"])
        self.assertIsNone(analyze(rows[:-1], source="formal; Fig. A")["fit"])
        self.assertIsNone(analyze(rows[4:], source="formal; Fig. A")["fit"])

    def test_duplicate_means_cannot_count_as_replicates(self):
        rows = observations()
        result = analyze([*rows, rows[0]])
        self.assertEqual(result["decision"], "无法判断")
        self.assertNotIn(7.5, result["fit"]["diameters_um"])

    def test_strong_curvature_and_wrong_force_scale(self):
        self.assertEqual(analyze(observations(beta=0.3))["decision"], "否定")
        self.assertEqual(analyze(observations(alpha=100))["decision"], "否定")
        self.assertEqual(analyze(observations(alpha=-10))["decision"], "无法判断")

    def test_interval_crossing_decision_thresholds(self):
        rows = observations(errors=(60, -80, 75, -80, 65, -65, 70))
        fit_result = analyze(rows)
        self.assertEqual(fit_result["decision"], "无法判断")
        fit = fit_result["fit"]
        lo, hi = fit["q_ci95"]
        self.assertLess(lo, fit["q"])
        self.assertLess(fit["q"], hi)
        self.assertTrue(lo < -0.20 or hi > 0.20)
        # Both Fieller endpoints must satisfy the defining two-sided t contrast.
        d = np.array(DIAMETERS)
        X = np.column_stack((d, d**2))
        y = np.array([row["force_uN"] for row in rows])
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        cov = np.linalg.inv(X.T @ X) * (np.sum((y - X @ coef)**2) / 5)
        for endpoint in (lo, hi):
            contrast = np.array([-endpoint, 100 * (1 - endpoint)])
            statistic = (contrast @ coef) / np.sqrt(contrast @ cov @ contrast)
            self.assertAlmostEqual(abs(statistic), t.ppf(0.975, 5))

    def test_denominator_interval_contains_zero(self):
        result = analyze(observations(alpha=0, errors=(20, -20, 20, -20, 20, -20, 0)))
        self.assertEqual(result["decision"], "无法判断")
        self.assertIsNone(result["fit"]["q_ci95"])
        self.assertLess(result["fit"]["force_at_100_ci95"][0], 0)
        self.assertGreater(result["fit"]["force_at_100_ci95"][1], 0)


if __name__ == "__main__":
    unittest.main()
