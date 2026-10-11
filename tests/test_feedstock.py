import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wsaf import feedstock as fs


class TestFeedstock(unittest.TestCase):
    def test_polymer_stoichiometry(self):
        pe = fs.polymer_feed("PE")
        self.assertAlmostEqual(pe.dry["C"], 0.8563, places=3)
        self.assertAlmostEqual(pe.dry["H"], 0.1437, places=3)
        pvc = fs.polymer_feed("PVC")
        self.assertAlmostEqual(pvc.dry["Cl"], 0.5672, places=3)
        pet = fs.polymer_feed("PET")
        self.assertAlmostEqual(pet.dry["O"], 0.3331, places=3)
        self.assertEqual(pe.bio_C, 0.0)

    def test_hhv_polyethylene(self):
        self.assertAlmostEqual(fs.polymer_feed("PE").hhv_dry(), 46.4, delta=0.02 * 46.4)

    def test_published_rows_close_to_100(self):
        for r in fs.params.load("msw_components"):
            tot = sum(float(r[e]) for e in fs.ELEMENTS)
            self.assertAlmostEqual(tot, 100.0, delta=2.0, msg=r["component"])

    def test_blend_conserves_carbon_and_tags(self):
        pe, food = fs.polymer_feed("PE"), fs.component_feed("food")
        b = fs.blend_as_received({pe: 0.3, food: 0.7})
        dry_pe, dry_food = 0.3 * 1.0, 0.7 * (1 - food.moisture)
        C_tot = dry_pe * pe.dry["C"] + dry_food * food.dry["C"]
        self.assertAlmostEqual(b.dry["C"] * (dry_pe + dry_food), C_tot, places=10)
        self.assertAlmostEqual(b.bio_C, dry_food * food.dry["C"] / C_tot, places=10)
        self.assertAlmostEqual(b.moisture, 0.7 * food.moisture, places=10)
        self.assertAlmostEqual(sum(b.dry.values()), 1.0, places=10)

    def test_archetypes_build(self):
        for r in fs.params.load("msw_archetypes"):
            comp = {k: float(v) for k, v in r.items() if k in fs.WAW_KEYS}
            f = fs.msw(comp)
            self.assertTrue(0 < f.bio_C < 1)


if __name__ == "__main__":
    unittest.main()
