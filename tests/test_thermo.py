import math, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import thermo as th

JANAF = {
    "H2": (0.0, 130.680, 30.205),
    "CO": (-110.527, 197.660, 33.183),
    "CO2": (-393.522, 213.785, 54.308),
    "H2O": (-241.826, 188.835, 41.268),
    "CH4": (-74.873, 186.251, 71.795),
    "N2": (0.0, 191.609, 32.762),
    "O2": (0.0, 205.147, 34.870),
}


def shomate_h(c, t):
    A, B, C, D, E, F, G, H = c
    return A * t + B * t**2 / 2 + C * t**3 / 3 + D * t**4 / 4 - E / t + F - H


def shomate_s(c, t):
    A, B, C, D, E, F, G, H = c
    return A * math.log(t) + B * t + C * t**2 / 2 + D * t**3 / 3 - E / (2 * t**2) + G


class TestThermo(unittest.TestCase):
    def test_reference_values(self):
        for sp, (h, s298, cp1000) in JANAF.items():
            self.assertAlmostEqual(th.dfh298(sp), h, delta=0.01, msg=sp)
            self.assertAlmostEqual(th.h_sensible(sp, 298.15), 0.0, delta=0.05, msg=sp)
            self.assertAlmostEqual(th.s(sp, 298.15), s298, delta=0.3, msg=sp)
            self.assertAlmostEqual(th.cp(sp, 1000.0), cp1000, delta=0.15, msg=sp)

    def test_range_continuity(self):
        for sp, ranges in th.SHOMATE.items():
            for (_, T, c1), (_, _, c2) in zip(ranges, ranges[1:]):
                self.assertAlmostEqual(shomate_h(c1, T / 1000), shomate_h(c2, T / 1000), delta=0.1, msg=f"{sp} H @ {T}")
                self.assertAlmostEqual(shomate_s(c1, T / 1000), shomate_s(c2, T / 1000), delta=0.2, msg=f"{sp} S @ {T}")

    def test_wgs_equilibrium(self):
        K = th.k_eq(th.WGS, 1000.0)
        self.assertAlmostEqual(math.log10(K), 0.156, delta=0.02)
        self.assertGreater(th.k_eq(th.WGS, 700.0), th.k_eq(th.WGS, 1100.0))

    def test_wgs_enthalpy(self):
        dh = sum(nu * th.h_abs(sp, 298.15) for sp, nu in th.WGS.items())
        self.assertAlmostEqual(dh, -41.17, delta=0.1)


if __name__ == "__main__":
    unittest.main()
