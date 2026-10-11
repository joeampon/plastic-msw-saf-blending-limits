import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import plant, synthesis as sy

LHV = {"H2": 241.83, "CO": 282.98, "CH4": 802.3}
LHV_TAR = 5053.0
CASES = [
    (a, pl, x)
    for a in ("us_residual_2018", "us_residual_2018_14C", "waw3_LIC")
    for pl in ("us_residual_2018", "PE", "PET")
    for x in (0.0, 0.2, 0.4)
]


class TestPlantClosure(unittest.TestCase):
    p = plant.load_process_params()

    def test_carbon_and_energy(self):
        for a, pl, x in CASES:
            r = plant.run_case(a, pl, x, True, self.p)
            self.assertLess(abs(r["carbon"]["closure"]), 1e-9 * r["carbon"]["feed"], (a, pl, x))
            self.assertLess(abs(r["gasifier_imbalance_kJ"]), 1e-3, (a, pl, x))
            g = r["syngas"]
            sr = sy.run(g, self.p)
            lhv_in = sum(g[k] * LHV[k] for k in LHV) + g["C10H8"] * LHV_TAR - 41.15 * sr["wgs_shift_mol"]
            t = sr["tail"]
            lhv_out = (
                sum(sr["fuels_MJ"].values()) * 1000
                + t["H2"] * LHV["H2"]
                + t["CO"] * LHV["CO"]
                + t["CH4"] * LHV["CH4"]
                + t["LHV_light_MJ"] * 1000
                + sr["q_ft_MJ"] * 1000
                + sr["tar_C"] / 10 * LHV_TAR
                - sr["H2_import_mol"] * LHV["H2"]
            )
            self.assertLess(abs(lhv_out - lhv_in) / lhv_in, 0.01, (a, pl, x, lhv_in, lhv_out))


if __name__ == "__main__":
    unittest.main()
