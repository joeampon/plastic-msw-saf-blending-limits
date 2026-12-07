import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import uncertainty as uq


class FakeCase:
    """Analytic carbon intensity and chlorine against plastic share x."""

    def __init__(self, ci, cl):
        self._ci, self._cl = ci, cl

    def value(self, x, name):
        return self._ci(x)

    def cl(self, x):
        return self._cl(x)


XS = np.round(np.arange(0, 0.901, 0.05), 3)


class TestLimitExact(unittest.TestCase):
    def test_crossing_found_between_grid_points(self):
        c = FakeCase(lambda x: 10 + 100 * x, lambda x: 0.005 + 0.02 * x)
        o = uq.limit_exact(c, "ci", 10.37, 0.01, XS)
        self.assertEqual(o["cls"], "from_zero")
        self.assertEqual(o["status"], "cross")
        self.assertAlmostEqual(o["x_star"], 0.0037, delta=5e-5)

    def test_chlorine_cap_binds_and_carbon_limit_reported(self):
        c = FakeCase(lambda x: 10 + 100 * x, lambda x: 0.005 + 0.02 * x)
        o = uq.limit_exact(c, "ci", 50.0, 0.01, XS)
        self.assertEqual(o["status"], "chlorine")
        self.assertAlmostEqual(o["x_star"], 0.25, delta=5e-5)
        self.assertAlmostEqual(o["x_carbon"], 0.40, delta=5e-5)

    def test_window_counts_as_zero_under_eq20(self):
        c = FakeCase(lambda x: 60 - 200 * x + 300 * x * x, lambda x: 0.0)
        o = uq.limit_exact(c, "ci", 40.0, 0.01, XS)
        self.assertEqual(o["cls"], "window")
        self.assertEqual(o["x_eq20"], 0.0)
        lo, hi = sorted(np.roots([300, -200, 20]))
        self.assertAlmostEqual(o["x_min"], lo, delta=5e-5)
        self.assertAlmostEqual(o["x_max"], hi, delta=5e-5)

    def test_no_feasible_share(self):
        c = FakeCase(lambda x: 90 + x, lambda x: 0.0)
        o = uq.limit_exact(c, "ci", 44.5, 0.01, XS)
        self.assertEqual((o["cls"], o["x_star"], o["x_eq20"]), ("none", 0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
