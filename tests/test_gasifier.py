import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import feedstock as fs, gasifier as gz, plant
from wsaf.constants import ATOMIC_MASS as AM


class TestGasifier(unittest.TestCase):
    def setUp(self):
        self.p = plant.load_process_params()

    def _closure(self, feed):
        r = gz.run(feed, self.p)
        g = r.gas
        d = feed.dry
        water = r.water_feed
        w_max = self.p["moisture_after_dryer"] / (1 - self.p["moisture_after_dryer"]) * 1000 / 18.015
        self.assertLessEqual(water, w_max + 1e-9)
        C_in = d["C"] * 1000 / AM["C"]
        C_out = g["CO"] + g["CO2"] + g["CH4"] + 10 * g["C10H8"] + r.char_C
        H_in = d["H"] * 1000 / AM["H"] + 2 * water + 2 * r.steam
        H_out = 2 * g["H2"] + 2 * g["H2O"] + 4 * g["CH4"] + 8 * g["C10H8"] + 3 * g["NH3"] + 2 * g["H2S"] + g["HCl"]
        O_in = d["O"] * 1000 / AM["O"] + water + r.steam + 2 * r.O2
        O_out = g["CO"] + 2 * g["CO2"] + g["H2O"]
        for a, b, n in ((C_in, C_out, "C"), (H_in, H_out, "H"), (O_in, O_out, "O")):
            self.assertAlmostEqual(a, b, delta=1e-6 * a, msg=f"{feed.name} {n}")
        return r

    def test_closure_range_of_feeds(self):
        msw = fs.msw(fs.archetype("us_residual_2018"))
        for poly in ("PE", "PS", "PET", "PVC", "us_residual_2018", "BluC_MPW"):
            for x in (0.0, 0.3, 0.7):
                f = fs.blend_as_received({msw: 1 - x, fs.added_plastic(poly): x}) if x else msw
                r = self._closure(f)
                self.assertGreater(r.O2, 0)
                self.assertTrue(0.4 < r.cge < 0.95, f"{poly} {x} cge={r.cge}")

    def test_plastic_raises_h2_co(self):
        msw = fs.msw(fs.archetype("us_residual_2018"))
        r0 = gz.run(msw, self.p)
        r1 = gz.run(fs.blend_as_received({msw: 0.6, fs.added_plastic("PE"): 0.4}), self.p)
        self.assertGreater(r1.gas["H2"] / r1.gas["CO"], r0.gas["H2"] / r0.gas["CO"])


if __name__ == "__main__":
    unittest.main()
