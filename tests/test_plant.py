import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import plant


class TestPlant(unittest.TestCase):
    def test_carbon_closure_and_tags(self):
        p = plant.load_process_params()
        for arch in ("us_residual_2018", "us_generation_2018", "waw3_LMIC"):
            for poly in ("PE", "PS", "PET", "PVC", "us_residual_2018", "BluC_MPW"):
                for x in (0.0, 0.2, 0.5, 0.8):
                    r = plant.run_case(arch, poly, x, False, p)
                    c = r["carbon"]
                    self.assertAlmostEqual(c["closure"], 0.0, delta=1e-6 * c["feed"], msg=f"{arch} {poly} {x}")
                    fos = sum(c["fossil"].values())
                    bio = sum(c["biogenic"].values())
                    self.assertAlmostEqual(fos, c["fossil_feed"], delta=1e-3 * c["feed"])
                    self.assertAlmostEqual(fos + bio, c["feed"] - 0, delta=1e-3 * c["feed"])
                    self.assertGreater(r["fuels_MJ"]["jet"], 0)


if __name__ == "__main__":
    unittest.main()
