import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from scipy.stats import triang
from wsaf import plant, lca, tea, feedstock as fs, uncertainty as uq


def ishigami(X, a=7.0, b=0.1):
    x = -np.pi + 2 * np.pi * X
    return np.sin(x[:, 0]) + a * np.sin(x[:, 1]) ** 2 + b * x[:, 2] ** 4 * np.sin(x[:, 0])


class TestNumerics(unittest.TestCase):
    def test_sobol_indices_ishigami(self):
        n, d = 8192, 3
        A, B, AB = uq.saltelli(n, d, seed=11)
        S1, ST, _ = uq.sobol_indices(ishigami(A), ishigami(B), np.array([ishigami(AB[i]) for i in range(d)]))
        a, b = 7.0, 0.1
        V = a**2 / 8 + b * np.pi**4 / 5 + b**2 * np.pi**8 / 18 + 0.5
        V1, V2, V13 = 0.5 * (1 + b * np.pi**4 / 5) ** 2, a**2 / 8, b**2 * np.pi**8 * (1 / 18 - 1 / 50)
        np.testing.assert_allclose(S1, [V1 / V, V2 / V, 0.0], atol=0.02)
        np.testing.assert_allclose(ST, [(V1 + V13) / V, V2 / V, V13 / V], atol=0.02)

    def test_triangular_ppf(self):
        u = np.linspace(0.001, 0.999, 999)
        for lo, mode, hi in ((0.0, 0.3, 1.0), (2.0, 2.0, 5.0), (2.0, 5.0, 5.0)):
            ref = triang.ppf(u, (mode - lo) / (hi - lo), loc=lo, scale=hi - lo)
            np.testing.assert_allclose(uq.tri_ppf(u, lo, mode, hi), ref, rtol=0, atol=1e-12)

    def test_sampling_at_the_mode_quantile(self):
        v = uq.to_values(np.array([[0.3]]), [("x", "a", 0.0, 0.3, 1.0)])
        self.assertAlmostEqual(v[0, 0], 0.3, places=12)

    def test_param_sets_map_each_input(self):
        spec = uq.ranged()
        row = np.array([m for (_, _, _, m, _) in spec], float)
        p, lp, tp = uq.param_sets(row, spec)
        self.assertEqual((p, lp, tp), (plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()))
        for j, (f, name, lo, _, hi) in enumerate(spec):
            row2 = row.copy()
            row2[j] = 0.5 * (lo + hi) + 0.123 * (hi - lo)
            got = uq.param_sets(row2, spec)
            if f == "feed":
                self.assertEqual(fs._OV.get(name), row2[j], name)
            else:
                self.assertEqual({"process": got[0], "lca": got[1], "tea": got[2]}[f][name], row2[j], name)
        fs.set_overrides({})

    def test_central_jet_selling_price(self):
        fs.set_overrides({})
        p, tp = plant.load_process_params(), tea.load_tea_params()
        for ccs, usd_gj in ((False, 30.8545), (True, 34.4664)):
            r = plant.run_case("us_residual_2018", "us_residual_2018", 0.0, ccs, p)
            self.assertAlmostEqual(tea.mfsp(r, tp)["MFSP_USD_GJ"], usd_gj, delta=0.001)

    def test_plastic_price_reaches_selling_price(self):
        p, tp = plant.load_process_params(), tea.load_tea_params()
        r = plant.run_case("us_residual_2018", "us_residual_2018", 0.2, False, p)
        a = tea.mfsp(r, tp)["MFSP_USD_GJ"]
        b = tea.mfsp(r, dict(tp, plastic_price=tp["plastic_price"] + 100))["MFSP_USD_GJ"]
        self.assertGreater(b, a + 1.0)

    def test_raw_msw_basis(self):
        p = plant.load_process_params()
        r = plant.run_case("us_residual_2018", "us_residual_2018", 0.0, False, p)
        comp = fs.archetype("us_residual_2018")
        tot = sum(comp.values())
        res = 1 - (comp["metal"] * p["mrf_recovery_metal"] + comp["glass"] * p["mrf_recovery_glass"]) / tot
        self.assertAlmostEqual(r["msw_raw_per_kg_dry"], r["msw_ar_per_kg_dry"] / res, places=12)

    def test_ghgrp_default_heating_value(self):
        self.assertAlmostEqual(fs.GHGRP_MSW_HHV, 11.572, delta=0.001)


if __name__ == "__main__":
    unittest.main()
