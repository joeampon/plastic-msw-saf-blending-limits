import sys, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import plant, lca, policy, feedstock as fs


class TestPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p, cls.lp = plant.load_process_params(), lca.load_lca_params()
        cls.r = plant.run_case("us_residual_2018", "us_residual_2018", 0.1, False, cls.p)

    def test_corsia_default_formula(self):
        o = policy.corsia(self.r, self.lp, "none", "default")
        self.assertAlmostEqual(o["core"], 5.2 + 170.5 * (1 - self.r["feed"].bio_C), places=9)

    def test_lec_food_only_by_hand(self):
        doc = min(0.50, fs.component_feed("food").dry["C"])
        q = doc * 0.84 * 0.5 * 1.0 * 16 / 12
        ch4n = q * (1 - 0.59) * (1 - 0.1)
        co2s = doc * (1 - 0.84) * 44 / 12
        hand = ch4n * 28 - ch4n * 44 / 16 - co2s
        r = {"archetype": "food only", "msw_raw_per_kg_dry": 1.0}
        lp = dict(self.lp, lf_capture_energy_eff=0.0)
        with mock.patch.object(policy, "_dry_composition", return_value=({"food": 1.0}, 1.0)):
            num, _ = policy.lec_kg_per_kg_dry_feed(r, lp)
        self.assertAlmostEqual(num, hand, places=12)
        self.assertGreater(num, 0)

    def test_lec_floored_at_zero(self):
        r = plant.run_case("us_residual_2018", "us_residual_2018", 0.0, False, self.p)
        lp = dict(self.lp, lf_collection=3)
        num, _ = policy.lec_kg_per_kg_dry_feed(r, lp)
        self.assertLess(num, 0)
        self.assertEqual(policy.corsia(r, lp, "landfill", "actual")["LEC"], 0.0)

    def test_eu_shares(self):
        e = policy.eu(self.r, self.lp, self.p, "incineration")
        self.assertTrue(0 < e["bio_energy_share"] < 1)
        self.assertLessEqual(e["eligible_share"], 1.0)
        self.assertLess(e["I_bio"], e["I_rcf"])


if __name__ == "__main__":
    unittest.main()
