import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from wsaf import plant, lca, policy, params, feedstock as fs, gasifier as gz, uncertainty as uq, landfill as lf
from wsaf.constants import ATOMIC_MASS as AM

P = plant.load_process_params()
LP = lca.load_lca_params()


class TestElementClosure(unittest.TestCase):
    def test_gasifier_N_S_Cl(self):
        for pl, x in (("us_residual_2018", 0.0), ("PVC", 0.05), ("PET", 0.3)):
            fs.set_overrides({})
            r = plant.run_case("us_residual_2018", pl, x, False, P)
            d, g = r["feed"].dry, r["syngas"]
            nN, nS, nCl = (d[e] * 1000 / AM[e] for e in ("N", "S", "Cl"))
            self.assertAlmostEqual(
                g["NH3"]
                + 2 * g["N2"]
                - 2 * (r["energy"]["O2_kg"] * 1000 / 31.998) * (1 - P["O2_purity"]) / P["O2_purity"],
                nN,
                places=9,
            )
            self.assertAlmostEqual(g["H2S"], nS, places=12)
            self.assertAlmostEqual(g["HCl"], nCl, places=12)


class TestRefinery(unittest.TestCase):
    def test_split_on_total_ft_product(self):
        fs.set_overrides({})
        msw, _, _ = plant.residual_msw("us_residual_2018", P)
        from wsaf import synthesis as sy

        sr = sy.run(gz.run(msw, P).gas, P)
        b = sr["ref_light_basis"]
        ssum = sum(P[k] for k in ("ref_jet", "ref_gasoline", "ref_diesel", "ref_lpg_fuelgas", "ref_unrecovered"))
        f_liq = (P["ref_jet"] + P["ref_gasoline"] + P["ref_diesel"]) / ssum
        self.assertAlmostEqual(b["liquids"] / b["total_C"], f_liq, places=9)
        self.assertGreaterEqual(b["refinery_gas"], 0.0)
        gas_share = (b["ft_C1C2"] + b["refinery_gas"]) / b["total_C"]
        self.assertAlmostEqual(gas_share, P["ref_lpg_fuelgas"] / ssum, places=9)

    def test_carbon_closure_all_polymers(self):
        for pl in ("PE", "PS", "PET", "PVC", "us_residual_2018"):
            for x in (0.0, 0.3, 0.9):
                r = plant.run_case("waw3_LMIC", pl, x, True, P)
                self.assertLess(abs(r["carbon"]["closure"]) / r["carbon"]["feed"], 1e-10)


class TestLandfill(unittest.TestCase):
    def test_ipcc_branch_capped_at_biogenic_carbon(self):
        lp = dict(LP, lf_material_DOCf=0.0, lf_DOCf=0.0, lf_collection=0)
        _, _, stored = lca._landfill_ch4_kg_per_kg_wet_msw("us_residual_2018", lp)
        comp = fs.archetype("us_residual_2018")
        tot = sum(comp.values())
        docs = {r["component"]: float(r["DOC_wet"]) for r in params.load("doc")}
        hand = 0.0
        for k, w in comp.items():
            if w <= 0 or k == "plastic" or k.startswith("rubber_leather") or k not in docs:
                continue
            f = fs.component_feed(k)
            hand += min(w / tot * docs[k], w / tot * (1 - f.moisture) * f.dry["C"] * f.bio_C)
        self.assertAlmostEqual(stored, hand * lca.MCO2 / 12.011, places=12)

    def test_corsia_eq3_has_no_mcf(self):
        r = plant.run_case("us_residual_2018", "us_residual_2018", 0.0, False, P)
        _, a = policy.lec_kg_per_kg_dry_feed(r, dict(LP, lec_MCF=1.0))
        _, b = policy.lec_kg_per_kg_dry_feed(r, dict(LP, lec_MCF=0.4))
        self.assertAlmostEqual(a["CO2s"], b["CO2s"], places=12)

    def test_category_capture_from_doc07(self):
        self.assertEqual(lf.lfgce("Food waste/sewage sludge", "temperate_wet", "moderate"), 0.59)
        self.assertEqual(lf.lfgce("Paper/textiles", "temperate_wet", "moderate"), 0.71)


class TestBlendingLimit(unittest.TestCase):
    def test_crossing_interpolated(self):
        xs = np.linspace(0, 0.9, 10)
        v, st = uq.x_star(xs, np.linspace(0, 9, 10), 4.5)
        self.assertEqual(st, "cross")
        self.assertAlmostEqual(v, 0.45, places=12)

    def test_chlorine_cap(self):
        xs = np.linspace(0, 0.9, 10)
        v, st = uq.x_star(xs, np.zeros(10), 1.0, np.linspace(0.002, 0.020, 10), 0.01)
        self.assertEqual(st, "chlorine")
        self.assertAlmostEqual(v, 0.4, places=12)

    def test_eq20_counts_window_as_zero(self):
        xs = np.linspace(0, 0.9, 10)
        ci = np.array([12, 10, 8, 6, 5, 6, 8, 10, 12, 14], float)
        self.assertEqual(uq.x_star_eq20(xs, ci, 9.0), 0.0)

    def test_window_reported(self):
        xs = np.linspace(0, 0.9, 10)
        ci = np.array([12, 10, 8, 6, 5, 6, 8, 10, 12, 14], float)
        v, st, xm = uq.x_star(xs, ci, 9.0, detail=True)
        self.assertEqual(st, "min")
        self.assertAlmostEqual(xm, 0.15, places=9)
        self.assertAlmostEqual(v, 0.65, places=9)

    def test_none_when_msw_alone_fails(self):
        xs = np.linspace(0, 0.9, 10)
        self.assertEqual(uq.x_star(xs, np.full(10, 20.0), 4.5)[1], "none")


class TestRuleBooks(unittest.TestCase):
    def test_bio_ccs_credit_switch(self):
        r = plant.run_case("us_residual_2018", "us_residual_2018", 0.2, True, P)
        on = policy.corsia(r, LP, "landfill", "actual", ccs_bio_credit=True)["core"]
        off = policy.corsia(r, LP, "landfill", "actual")["core"]
        self.assertGreater(off, on)
        r0 = plant.run_case("us_residual_2018", "us_residual_2018", 0.2, False, P)
        self.assertAlmostEqual(
            policy.corsia(r0, LP, "landfill", "actual")["core"],
            policy.corsia(r0, LP, "landfill", "actual", ccs_bio_credit=True)["core"],
            places=12,
        )


class TestFeedOverrides(unittest.TestCase):
    def setUp(self):
        fs.set_overrides({})
        self.addCleanup(fs.set_overrides, {})

    def test_overrides_change_and_restore(self):
        base = fs.msw(fs.archetype("us_residual_2018")).bio_C
        fs.set_overrides({"msw.plastic_factor": 1.2, "textiles.bio_C": 0.4})
        changed = fs.msw(fs.archetype("us_residual_2018")).bio_C
        fs.set_overrides({})
        self.assertNotAlmostEqual(base, changed, places=4)
        self.assertAlmostEqual(base, fs.msw(fs.archetype("us_residual_2018")).bio_C, places=12)

    def test_14c_calibration_holds_under_overrides(self):
        for ov in ({}, {"msw.plastic_factor": 0.8}, {"textiles_14C.bio_C": 0.6}):
            fs.set_overrides(ov)
            k = fs.c14_plastic_factor()
            c = {fs.C14_SWAP.get(kk, kk): v for kk, v in fs._raw_archetype("us_combusted_2018").items()}
            c["plastic"] *= k
            self.assertAlmostEqual(1 - fs.msw(c).bio_C, 0.40, places=6)

    def test_composition_factor_override(self):
        base = fs.archetype("us_residual_2018")["food"]
        fs.set_overrides({"msw.food_factor": 1.1})
        self.assertAlmostEqual(fs.archetype("us_residual_2018")["food"], 1.1 * base, places=12)


class TestDataFiles(unittest.TestCase):
    def test_no_placeholders_anywhere(self):
        from wsaf import params

        params.require_all_verified()

    def test_csv_rows_rectangular(self):
        import csv

        root = Path(__file__).resolve().parents[1] / "data"
        for f in root.rglob("*.csv"):
            lines = [l for l in f.read_text(encoding="utf-8").splitlines(keepends=True) if not l.startswith("#")]
            rows = [r for r in csv.reader(lines) if any(x.strip() for x in r)]
            self.assertTrue(all(len(r) == len(rows[0]) for r in rows), f.name)


if __name__ == "__main__":
    unittest.main()
