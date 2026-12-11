import sys, argparse, time
from pathlib import Path
from multiprocessing import Pool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from scipy.optimize import brentq
from wsaf import plant, lca, tea, policy, feedstock as fs, uncertainty as uq, envelope as ev
from common import require

RES = ROOT / "results"
US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
XS = np.round(np.arange(0, 0.901, 0.025), 3)
XD = np.round(np.arange(0, 0.9001, 0.005), 3)
fs.set_overrides({})
p0, lp0, tp0 = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()
CLMAX = p0["feed_Cl_max_dry"]
PHYS = [f"CI_{cf}" for cf in ("none", "landfill", "incineration", "us_mix")]
ROWS = [(m, t) for m in PHYS for t in ev.TARGETS] + [
    ("corsia_default_lec", "CORSIA 10%"),
    ("corsia_actual_lec", "CORSIA 10%"),
    ("corsia_actual_lec_biocredit", "CORSIA 10%"),
]


def limits(arch, p, lp, rows=ROWS, plastic=MIX, ccs=True, feed_ov=None, xs=XS):
    fs.set_overrides(feed_ov or {})
    try:
        c = uq.Case(arch, plastic, ccs, p, lp)
        cl = np.array([c.cl(x) for x in xs])
        out = []
        for m, t in rows:
            ci = np.array([c.value(x, m) for x in xs])
            o = uq.limit_exact(c, m, ev.threshold(t, lp), p["feed_Cl_max_dry"], xs, ci, cl)
            out.append({"archetype": arch, "plastic": plastic, "ccs": ccs, "method": m, "target": t, "CI_at_0": ci[0], **o})
        r0, r2 = c.run(0.0), c.run(0.2)
        perf = {
            "jet_MJ_per_kg_dry_x0": r0["fuels_MJ"]["jet"],
            "jet_MJ_per_kg_dry_x20": r2["fuels_MJ"]["jet"],
            "liquids_MJ_per_kg_dry_x0": sum(r0["fuels_MJ"].values()),
            "carbon_to_liquids_x0": r0["carbon_eff_liquids"],
            "carbon_to_liquids_x20": r2["carbon_eff_liquids"],
            "agr_CO2_kg_per_kg_dry_x0": r0["co2_agr_kg"],
            "agr_CO2_kg_per_kg_dry_x20": r2["co2_agr_kg"],
            "net_power_MJ_per_kg_dry_x0": r0["energy"]["net_power"],
            "ft_H2_limited_x0": bool(r0["ft_CO_conv_eff"] < p["ft_CO_conv"] - 1e-9),
        }
        return out, perf
    finally:
        fs.set_overrides({})


def hl_commercial():
    ref = 22.55 / (34.47 + 37.11 + 22.55 + 2.59)

    def gap(hl):
        g = plant.run_case(US, MIX, 0.0, False, dict(p0, heat_loss_frac=hl))["syngas"]
        return g["CO2"] / sum(g[k] for k in ("H2", "CO", "CO2", "CH4")) - ref

    return brentq(gap, p0["heat_loss_frac"], 0.30, xtol=1e-5)


PLANT_SETTINGS = {
    "central": ("Central case", {}),
    "commercial": ("Gasifier calibrated to the commercial plant's CO2 share", "HL"),
    "slip_plastic": ("CH4/tar slip rises with blend raw-gas hydrocarbons (vs MSW alone)", {"reformer_slip_mode": 1}),
    "slip_biomass": ("CH4/tar slip scaled to raw-gas hydrocarbons (vs biomass design)", {"reformer_slip_mode": 2}),
    "ref_t22": ("Refinery: de Klerk Table 22", {"ref_jet": 0.570, "ref_gasoline": 0.196, "ref_lpg_fuelgas": 0.188}),
    "ref_diesel": ("Refinery keeps 12% diesel", {"ref_diesel": 0.12}),
    "alpha_085": ("FT alpha 0.85", {"ft_alpha": 0.85}),
    "alpha_092": ("FT alpha 0.92", {"ft_alpha": 0.92}),
    "ch4sel_004": ("FT CH4 selectivity 4%", {"ft_CH4_sel": 0.04}),
    "ch4sel_012": ("FT CH4 selectivity 12%", {"ft_CH4_sel": 0.12}),
    "ftconv_060": ("FT CO conversion 60%", {"ft_CO_conv": 0.60}),
    "ftconv_085": ("FT CO conversion 85%", {"ft_CO_conv": 0.85}),
    "agr_090": ("AGR removes 90% of CO2", {"agr_CO2_removal": 0.90}),
    "agr_099": ("AGR removes 99% of CO2", {"agr_CO2_removal": 0.99}),
}


def _plant_task(args_):
    key, ov, hl = args_
    lab, po = PLANT_SETTINGS[key]
    po = {"heat_loss_frac": hl} if po == "HL" else po
    out = []
    for a in (US, US14):
        rows, perf = limits(a, dict(p0, **po), lp0)
        for r in rows:
            out.append({"setting": key, "label": lab, **r, **perf})
    return out


def plant_settings(pool):
    hl = hl_commercial()
    rows = [r for b in pool.map(_plant_task, [(k, None, hl) for k in PLANT_SETTINGS]) for r in b]
    df = pd.DataFrame(rows)
    df["heat_loss_commercial"] = hl
    df.to_csv(RES / "ext_plant_settings.csv", index=False, lineterminator="\n")
    return df


FATES = ("landfill", "us_mix", "incineration")


def plastic_fate():
    rows = []
    for a in (US, US14):
        r, _ = limits(a, p0, lp0, rows=[(f"CI_{m}+{q}", t) for m in FATES for q in FATES for t in ev.TARGETS])
        for d in r:
            m, q = d["method"][3:].split("+")
            rows.append({"msw_fate": m, "plastic_fate": q, **d})
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_plastic_fate.csv", index=False, lineterminator="\n")
    return df


GHGRP = [
    ("median (central)", 0.60),
    ("IQR upper biogenic", 0.63),
    ("IQR lower biogenic", 0.58),
    ("P95 biogenic", 0.69),
    ("P5 biogenic", 0.52),
    ("median without default 0.60 values", 0.61),
    ("plant median of medians", 0.60),
    ("plant median of medians without 0.60 values", 0.595),
    ("highest facility mean", 0.729),
    ("lowest facility mean", 0.50),
    ("Swiss plants, mean (Mohn et al. 2012)", 0.52),
]


def c14():
    rows = []
    comp = {
        "landfilled (plant feed)": fs.msw(fs.archetype("us_residual_2018")),
        "combusted (calibration basis)": fs.msw(fs.archetype("us_combusted_2018")),
    }
    for lab, m in comp.items():
        rows.append({"item": f"EPA composition, {lab}", "fossil_C_share": 1 - m.bio_C})
    base = fs.C14_TARGET_FOSSIL
    try:
        for lab, bio in GHGRP:
            fs.C14_TARGET_FOSSIL = 1 - bio
            k = fs.c14_plastic_factor()
            m_l = fs.msw(fs.archetype("us_residual_2018_14C"))
            r0 = plant.run_case(US14, MIX, 0.0, True, p0)
            lim, _ = limits(
                US14,
                p0,
                lp0,
                rows=[
                    ("CI_none", "50%"),
                    ("CI_landfill", "50%"),
                    ("CI_us_mix", "50%"),
                    ("corsia_default_lec", "CORSIA 10%"),
                    ("corsia_actual_lec", "CORSIA 10%"),
                ],
            )
            d = {
                "item": lab,
                "biogenic_fraction_measured": bio,
                "fossil_C_share_target": 1 - bio,
                "plastic_factor": k,
                "fossil_C_share_plant_feed_x0": 1 - r0["feed"].bio_C,
                "fossil_C_share_landfilled_composition": 1 - m_l.bio_C,
                "corsia_default_core_x0": policy.corsia(r0, lp0, "landfill", "default")["core"],
            }
            for o in lim:
                d[f"CI0|{o['method']}|{o['target']}"] = o["CI_at_0"]
                d[f"xstar|{o['method']}|{o['target']}"] = o["x_star"]
                d[f"status|{o['method']}|{o['target']}"] = o["status"]
            rows.append(d)
        nbc_crit = (ev.threshold("CORSIA 10%", lp0) - policy.CORSIA_DEFAULT[0]) / policy.CORSIA_DEFAULT[1]

        def gap(f):
            fs.C14_TARGET_FOSSIL = f
            r = plant.run_case(US14, MIX, 0.0, True, p0)
            return policy.corsia(r, lp0, "landfill", "default")["LCEF"] - ev.threshold("CORSIA 10%", lp0)

        f_crit = brentq(gap, 0.30, 0.50, xtol=1e-6)
        rows.append(
            {
                "item": "critical measured fossil share for CORSIA default-value eligibility of MSW alone (with LEC)",
                "fossil_C_share_target": f_crit,
                "biogenic_fraction_measured": 1 - f_crit,
                "note": f"non-biogenic share of plant-feed carbon at the threshold without LEC: {nbc_crit:.4f}",
            }
        )
    finally:
        fs.C14_TARGET_FOSSIL = base
        fs._K14.clear()
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_c14.csv", index=False, lineterminator="\n")
    return df


def waw3_disposal_shares():
    d = pd.read_csv(ROOT / "data" / "raw" / "what_a_waste" / "waw3_country.csv")
    d["group"] = d.income_id_2022.replace({"UMC (2019)": "UMIC"})
    cols = {
        "dumpsite": "waste_treatment_open_dumpsite_percent",
        "controlled": "waste_treatment_controlled_landfill_percent",
        "sanitary_lfg": "waste_treatment_sanitary_landfill_landfill_gas_system_percent",
        "unspecified": "waste_treatment_landfill_unspecified_percent",
    }
    for c in cols.values():
        d[c] = pd.to_numeric(d[c], errors="coerce")
    tot = d[list(cols.values())].sum(axis=1, min_count=1)
    g = d[tot > 0].copy()
    for k, c in cols.items():
        g[k] = g[c].fillna(0) / tot[tot > 0]
    out = g.groupby("group")[list(cols)].mean()
    out["n_countries"] = g.groupby("group").size()
    return out.loc[["HIC", "UMIC", "LMIC", "LIC"]]


REGIMES = {
    "sanitary_moderate": {},
    "managed_no_gas": {"lf_collection": 0, "lec_collection": "none"},
    "dumpsite": {"lf_MCF": 0.8, "lec_MCF": 0.8, "lf_collection": 0, "lf_OX": 0.0, "lec_collection": "none"},
}


def landfill_regime():
    sh = waw3_disposal_shares()
    rows = []
    for grp in sh.index:
        a = f"waw3_{grp}"
        w = {
            "dumpsite": sh.loc[grp, "dumpsite"],
            "managed_no_gas": sh.loc[grp, "controlled"] + sh.loc[grp, "unspecified"],
            "sanitary_moderate": sh.loc[grp, "sanitary_lfg"],
        }
        c = uq.Case(a, MIX, True, p0, lp0)
        cl = np.array([c.cl(x) for x in XS])
        curves = {}
        for k, ov in REGIMES.items():
            c.lp = dict(lp0, **ov)
            curves[k] = np.array([c.value(x, "CI_landfill") for x in XS])
        c.lp = lp0
        curves["matched"] = sum(w[k] * curves[k] for k in REGIMES)
        thr = ev.threshold("50%", lp0)
        for k, cv in curves.items():
            if k == "matched":
                xg, st = uq.x_star(XS, cv, thr, cl, CLMAX)
                xc, stc = uq.x_star(XS, cv, thr)
            else:
                c.lp = dict(lp0, **REGIMES[k])
                o = uq.limit_exact(c, "CI_landfill", thr, CLMAX, XS, cv, cl)
                c.lp = lp0
                xg, st, xc, stc = o["x_star"], o["status"], o["x_carbon"], o["status_carbon"]
            rows.append(
                {
                    "group": grp,
                    "regime": k,
                    "weight": w.get(k, np.nan),
                    "share_dumpsite": w["dumpsite"],
                    "share_managed_no_gas": w["managed_no_gas"],
                    "share_sanitary_lfg": w["sanitary_moderate"],
                    "n_countries": int(sh.loc[grp, "n_countries"]),
                    "CI_at_0": cv[0],
                    "x_star": xg,
                    "status": st,
                    "x_star_carbon_only": xc,
                    "status_carbon_only": stc,
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_landfill_regime.csv", index=False, lineterminator="\n")
    return df


def cl_components():
    f = ROOT / "data" / "raw" / "chlorine" / "nbs1985_component_chlorine.csv"
    if not f.exists():
        return None
    lit = pd.read_csv(f, comment="#")
    rows = []
    for setting in ("low", "central", "high"):
        ov = {f"{r.component}.Cl": float(getattr(r, f"Cl_{setting}")) for r in lit.itertuples()}
        fs.set_overrides(ov)
        m = fs.msw(fs.archetype("us_combusted_2018"))
        r0 = plant.run_case(US, MIX, 0.0, True, p0)
        fs.set_overrides({})
        lim, _ = limits(US, p0, lp0, rows=[("CI_us_mix", "50%"), ("CI_landfill", "50%")], feed_ov=ov)
        lim14, _ = limits(US14, p0, lp0, rows=[("CI_us_mix", "50%")], feed_ov=ov)
        for o in lim + lim14:
            rows.append(
                {
                    "setting": setting,
                    "combusted_MSW_Cl_dry": m.dry["Cl"],
                    "plant_feed_Cl_dry_x0": r0["feed"].dry["Cl"],
                    **{k: o[k] for k in ("archetype", "method", "target", "x_star", "status", "x_carbon", "x_cl")},
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_cl_components.csv", index=False, lineterminator="\n")
    return df


def tea_at_limits():
    rows = []
    for a in (US, US14):
        lim, _ = limits(a, p0, lp0, rows=[("CI_none", "50%"), ("CI_landfill", "50%"), ("CI_us_mix", "50%")])
        c = uq.Case(a, MIX, True, p0, lp0)
        m0 = tea.mfsp(c.run(0.0), tp0)["MFSP_USD_GJ"]
        for o in lim:
            x = o["x_star"]
            mx = tea.mfsp(c.run(x), tp0)["MFSP_USD_GJ"]
            ci0, cix = c.value(0.0, o["method"]), c.value(x, o["method"])
            for pf in (tp0["fossil_jet_price"], 17.8):
                rows.append(
                    {
                        "archetype": a,
                        "method": o["method"],
                        "target": o["target"],
                        "x_star": x,
                        "status": o["status"],
                        "fossil_jet_price": pf,
                        "MFSP_x0": m0,
                        "MFSP_xstar": mx,
                        "CI_x0": ci0,
                        "CI_xstar": cix,
                        "abatement_x0": 1e3 * (m0 - pf) / (89 - ci0),
                        "abatement_xstar": 1e3 * (mx - pf) / (89 - cix),
                    }
                )
    pd.DataFrame(rows).to_csv(RES / "ext_tea_at_limits.csv", index=False, lineterminator="\n")
    sweep = []
    lo_pp, hi_pp = -50.0, 100.0
    lo_tf, hi_tf = -93.1, -47.6
    for a in (US, US14):
        c = uq.Case(a, MIX, True, p0, lp0)
        r0, r20 = c.run(0.0), c.run(0.2)
        for pp in np.linspace(lo_pp, hi_pp, 13):
            for tf in np.linspace(lo_tf, hi_tf, 11):
                tq = dict(tp0, plastic_price=pp, tipping_fee=tf)
                sweep.append(
                    {
                        "archetype": a,
                        "plastic_price": pp,
                        "tipping_fee": tf,
                        "MFSP_x0": tea.mfsp(r0, tq)["MFSP_USD_GJ"],
                        "MFSP_x20": tea.mfsp(r20, tq)["MFSP_USD_GJ"],
                    }
                )
        for tf in (lo_tf, tp0["tipping_fee"], hi_tf):

            def g(pp):
                tq = dict(tp0, plastic_price=pp, tipping_fee=tf)
                return tea.mfsp(r20, tq)["MFSP_USD_GJ"] - tea.mfsp(r0, tq)["MFSP_USD_GJ"]

            sweep.append(
                {"archetype": a, "tipping_fee": tf, "breakeven_plastic_price": brentq(g, -1000, 1000, xtol=1e-6)}
            )
    s = pd.DataFrame(sweep)
    s["dMFSP_20"] = s.MFSP_x20 - s.MFSP_x0
    s.to_csv(RES / "ext_tea_sweep.csv", index=False, lineterminator="\n")
    return s


DENSE_CASES = [(US, "CI_landfill", "50%"), (US, "CI_us_mix", "50%"), (US14, "corsia_default_lec", "CORSIA 10%"), (US14, "corsia_actual_lec", "CORSIA 10%"), (US, "CI_none", "EU 70%"), (US14, "CI_landfill", "CORSIA 10%")]


def _dense_one(row):
    spec = uq.ranged()
    p, lp, tp = uq.param_sets(row, spec)
    out = []
    cases = {}
    for a, m, t in DENSE_CASES:
        if a not in cases:
            cases[a] = uq.Case(a, MIX, True, p, lp)
        c = cases[a]
        thr = ev.threshold(t, lp)
        xmc = np.round(np.arange(0, 0.901, 0.05), 3)
        o5 = uq.limit_exact(c, m, thr, p["feed_Cl_max_dry"], xmc)
        od = uq.limit_exact(c, m, thr, p["feed_Cl_max_dry"], XD)
        ci5 = np.array([c.value(x, m) for x in xmc])
        cl5 = np.array([c.cl(x) for x in xmc])
        xg, stg = uq.x_star(xmc, ci5, thr, cl5, p["feed_Cl_max_dry"])
        out.append([o5["x_eq20"], od["x_eq20"], o5["x_star"], od["x_star"], {"from_zero": 0, "window": 1, "none": 2}[o5["cls"]], {"from_zero": 0, "window": 1, "none": 2}[od["cls"]], xg])
    fs.set_overrides({})
    return out


def dense_check(pool, n):
    spec = uq.ranged()
    rng = np.random.default_rng(42)
    V = uq.to_values(rng.random((n, len(spec))), spec)
    res = np.array(pool.map(_dense_one, list(V), chunksize=4))
    rows = []
    for j, (a, m, t) in enumerate(DENSE_CASES):
        r = res[:, j, :]
        d = np.abs(r[:, 0] - r[:, 1])
        rows.append(
            {
                "archetype": a,
                "method": m,
                "target": t,
                "n_draws": n,
                "max_abs_diff_eq20_5pp_exact_vs_0.5pp_exact": float(d.max()),
                "n_diff_gt_0.001": int((d > 0.001).sum()),
                "n_class_mismatch": int((r[:, 4] != r[:, 5]).sum()),
                "n_windows_5pp": int((r[:, 4] == 1).sum()),
                "n_windows_0.5pp": int((r[:, 5] == 1).sum()),
                "max_abs_diff_grid_interp_vs_0.5pp_exact": float(np.max(np.abs(r[:, 6] - r[:, 3]))),
                "p50_0.5pp": float(np.median(r[:, 1])),
                "p50_5pp": float(np.median(r[:, 0])),
            }
        )
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_grid_check.csv", index=False, lineterminator="\n")
    return df


DOM_SETTINGS = ["central", "commercial", "slip_biomass", "ref_t22", "ftconv_060", "ftconv_085"]
POLYMERS = ["PE", "PP", "PS", "PET", MIX]


def _dom_task(args_):
    key, hl = args_
    lab, po = PLANT_SETTINGS[key]
    po = {"heat_loss_frac": hl} if po == "HL" else po
    p = dict(p0, **po)
    out = []
    for pl in POLYMERS:
        rows, _ = limits(US, p, lp0, rows=[("CI_landfill", "50%"), ("CI_us_mix", "50%"), ("CI_none", "50%"), ("corsia_actual_lec", "CORSIA 10%"), ("corsia_actual_lec_biocredit", "CORSIA 10%")], plastic=pl)
        for r in rows:
            out.append({"setting": key, **{k: r[k] for k in ("plastic", "method", "target", "x_star", "x_carbon", "status")}})
    return out


def dominance(pool):
    hl = hl_commercial()
    df = pd.DataFrame([r for b in pool.map(_dom_task, [(k, hl) for k in DOM_SETTINGS]) for r in b])
    df.to_csv(RES / "ext_dominance.csv", index=False, lineterminator="\n")
    s = []
    for key, g in df.groupby("setting"):
        poly = g[g.method == "CI_landfill"].x_carbon
        mix = g[g.plastic == MIX].x_carbon
        s.append(
            {
                "setting": key,
                "spread_across_polymers_landfill_50": float(poly.max() - poly.min()),
                "spread_across_rules_and_counterfactuals_US_mix": float(mix.max() - mix.min()),
            }
        )
    pd.DataFrame(s).to_csv(RES / "ext_dominance_summary.csv", index=False, lineterminator="\n")
    return df


COMP_KEYS = ["food", "paper_cardboard", "yard_green", "wood", "textiles", "rubber_leather", "plastic", "glass", "metal", "misc_inorganic", "other"]


def _comp_one(args_):
    ov = args_
    out = []
    for a in (US, US14):
        rows, _ = limits(a, p0, lp0, rows=[("CI_landfill", "50%"), ("CI_us_mix", "50%"), ("corsia_actual_lec", "CORSIA 10%")], feed_ov=ov, xs=np.round(np.arange(0, 0.901, 0.05), 3))
        out += [r["x_eq20"] for r in rows]
    return out


def correlated_composition(pool, n):
    base = fs.archetype("us_residual_2018")
    keys = [k for k in COMP_KEYS if base.get(k, 0) > 0]
    w = np.array([base[k] for k in keys]) / sum(base[k] for k in keys)
    spec = {r["name"]: r for r in fs.params.load("feed")}
    lo, hi = float(spec["msw.food_factor"]["low"]), float(spec["msw.food_factor"]["high"])
    cv_food = (hi - lo) / np.sqrt(24)
    wf = w[keys.index("food")]
    conc = (1 - wf) / (wf * cv_food**2) - 1
    rng = np.random.default_rng(7)
    D = rng.dirichlet(conc * w, size=n)
    ov_d = [{f"msw.{k}_factor": float(D[i, j] / w[j]) for j, k in enumerate(keys)} for i in range(n)]

    def tri(name, u):
        r = spec[name]
        return float(uq.tri_ppf(u, float(r["low"]), float(r["value"]), float(r["high"])))

    U = rng.random((n, 2))
    ov_i = [{"msw.food_factor": tri("msw.food_factor", U[i, 0]), "msw.plastic_factor": tri("msw.plastic_factor", U[i, 1])} for i in range(n)]
    rd = np.array(pool.map(_comp_one, ov_d, chunksize=4))
    ri = np.array(pool.map(_comp_one, ov_i, chunksize=4))
    food_j = keys.index("food")
    labels = [f"{a}|{m}|{t}" for a in (US, US14) for m, t in (("CI_landfill", "50%"), ("CI_us_mix", "50%"), ("corsia_actual_lec", "CORSIA 10%"))]
    rows = []
    for j, lab in enumerate(labels):
        for name, r in (("Dirichlet (all components, sum to one)", rd), ("independent factors (food, plastic)", ri)):
            q = np.percentile(r[:, j], [5, 50, 95])
            rows.append({"case": lab, "sampling": name, "n": n, "p5": q[0], "p50": q[1], "p95": q[2], "concentration": conc, "food_share_cv_dirichlet": float(D[:, food_j].std() / D[:, food_j].mean()), "plastic_share_cv_dirichlet": float(D[:, keys.index("plastic")].std() / D[:, keys.index("plastic")].mean())})
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_correlated_composition.csv", index=False, lineterminator="\n")
    return df


def convergence():
    rows = []
    L = np.load(RES / "mc_limits.npz", allow_pickle=False)
    keys, cases, lim = list(L["keys"]), list(L["cases"]), L["lim"]
    for case, key in ((f"{US}|{MIX}|True", "CI_landfill|50%"), (f"{US}|{MIX}|True", "CI_us_mix|50%"), (f"{US14}|{MIX}|True", "corsia_actual_lec|CORSIA 10%"), (f"{US}|{MIX}|True", "CI_none|50%")):
        v = lim[:, cases.index(case), keys.index(key), 0]
        for n in (250, 500, 1000, 1500, len(v)):
            q = np.percentile(v[:n], [5, 50, 95])
            rows.append({"analysis": "Monte Carlo", "case": f"{case}|{key}", "N": n, "p5": q[0], "p50": q[1], "p95": q[2]})
    S = np.load(RES / "sobol_evals.npz", allow_pickle=False)
    f, cols, N, D = S["f"], list(S["cols"]), int(S["n"]), int(S["d"])
    names = [f"{fl}:{nm}" for fl, nm, *_ in uq.ranged()]
    for j, col in enumerate(cols):
        y = f[:, j]
        fA, fB, fAB = y[:N], y[N : 2 * N], y[2 * N :].reshape(D, N)
        _, ST_full, _ = uq.sobol_indices(fA, fB, fAB)
        top = np.argsort(ST_full)[::-1][:5]
        for n in (128, 256, 512, N):
            if n > N:
                continue
            _, ST, _ = uq.sobol_indices(fA[:n], fB[:n], fAB[:, :n])
            for i in top:
                rows.append({"analysis": "Sobol", "case": col, "N": n, "param": names[i], "ST": float(ST[i])})
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_convergence.csv", index=False, lineterminator="\n")
    return df


def ft_h2_limited():
    M = np.load(RES / "mc_curves.npz", allow_pickle=False)
    h = M["h2_limited"]
    rows = []
    for i, c in enumerate(M["cases"]):
        rows.append({"case": str(c), "share_draws_H2_limited_x0": float(h[:, i, 0].mean()), "share_draws_H2_limited_any_x": float(h[:, i, :].any(axis=1).mean())})
    df = pd.DataFrame(rows)
    df.to_csv(RES / "ext_ft_h2_limited.csv", index=False, lineterminator="\n")
    return df


def light_ends(pool):
    spec = uq.ranged()
    rng = np.random.default_rng(42)
    V = uq.to_values(rng.random((2000, len(spec))), spec)
    rows = []
    for s_ in (0.04, 0.07, 0.08, 0.09, 0.095, 0.10, 0.11, 0.12):
        for a in (0.85, 0.90, 0.92):
            r = plant.run_case(US, MIX, 0.0, True, dict(p0, ft_CH4_sel=s_, ft_alpha=a))
            rows.append({"ft_CH4_sel": s_, "ft_alpha": a, "jet_MJ_per_kg_dry": r["fuels_MJ"]["jet"], "liquids_MJ_per_kg_dry": sum(r["fuels_MJ"].values())})
    res = pool.map(_le_one, list(V), chunksize=20)
    df = pd.DataFrame(rows)
    df["share_MC_draws_yield_responds_to_alpha"] = float(np.mean(res))
    df.to_csv(RES / "ext_refinery_light_ends.csv", index=False, lineterminator="\n")
    return df


def _le_one(row):
    spec = uq.ranged()
    p, lp, tp = uq.param_sets(row, spec)
    j1 = plant.run_case(US, MIX, 0.0, True, p)["fuels_MJ"]["jet"]
    a2 = p["ft_alpha"] + 0.005 if p["ft_alpha"] < 0.915 else p["ft_alpha"] - 0.005
    j2 = plant.run_case(US, MIX, 0.0, True, dict(p, ft_alpha=a2))["fuels_MJ"]["jet"]
    fs.set_overrides({})
    return abs(j1 - j2) > 1e-9


def ledger():
    """Every emission item of the central case (EPA composition, US resin mix, capture, landfill counterfactual) under
    each accounting method, g CO2e per MJ jet; each column sums to the carbon intensity the model reports."""
    MC = 44.009 / 1000
    rows = []
    for x in (0.0, 0.2):
        r = plant.run_case(US, MIX, x, True, p0)
        jet, liq, prod = policy._products(r)
        c = r["carbon"]
        ph = lca.carbon_intensity(r, lp0, "landfill")
        br = ph["breakdown_g_per_MJ"]
        it = policy._plant_items(r, lp0, ccs_bio_credit=False)
        co = policy.corsia(r, lp0, "landfill", "actual")
        eu = policy.eu(r, lp0, p0, "landfill")
        g = lambda v: v / prod * 1000
        agr_all, flue_all = c["agr"] * MC, c["flue"] * MC
        agr_b = c["biogenic"]["agr"] * MC
        flue_b = c["biogenic"]["flue"] * MC
        jet_C_f = c["fossil"]["fuels"] * r["fuels_C_share_jet"] * MC
        jet_C_all = c["fuels"] * r["fuels_C_share_jet"] * MC
        common = {k: it[k] for k in ("ccs_ts", "msw_collection", "plastic_collection", "chemicals", "h2", "ash", "power_import")}
        items = [
            ("Fossil CO2 in jet fuel, burned", br["fuel_combustion_fossil"], jet_C_f / jet * 1000, 0.0, None),
            ("Biogenic CO2 in jet fuel, burned", 0.0, 0.0, 0.0, None),
            ("All CO2 in jet fuel, burned (e_u)", None, None, None, jet_C_all / jet * 1000),
            ("Fossil CO2 in flue gas", br["flue_fossil"], g(it["flue_fossil"]), 0.0, None),
            ("Biogenic CO2 in flue gas", 0.0, 0.0, 0.0, None),
            ("All CO2 in flue gas", None, None, None, g(flue_all)),
            ("AGR CO2 stored: fossil", 0.0, 0.0, None, 0.0),
            ("AGR CO2 stored: biogenic (removal)", br["ccs_biogenic_removal"], 0.0, None, 0.0),
            ("AGR CO2 stored: all carbon (removal)", None, None, g(-agr_all), None),
            ("CO2 transport and storage", br["ccs_transport_storage"], g(common["ccs_ts"]), g(common["ccs_ts"]), g(common["ccs_ts"])),
            ("MSW collection", br["msw_collection"], g(common["msw_collection"]), g(common["msw_collection"]), g(common["msw_collection"])),
            ("Plastic collection and sorting", br.get("plastic_collection_sorting", 0.0), g(common["plastic_collection"]),
             g(common["plastic_collection"]), g(common["plastic_collection"])),
            ("Chemicals and catalysts", br["chemicals"], g(common["chemicals"]), g(common["chemicals"]), g(common["chemicals"])),
            ("Ash disposal", br["ash"], g(common["ash"]), g(common["ash"]), g(common["ash"])),
            ("Hydrogen import", br["h2_import"], g(common["h2"]), g(common["h2"]), g(common["h2"])),
            ("Electricity: export displaces grid (physical) or import charged", br["power"], g(common["power_import"]),
             g(common["power_import"]), g(common["power_import"])),
            ("Counterfactual: landfill avoided (physical) or LEC (CORSIA)", br["counterfactual_credit"], -co["LEC"], 0.0, 0.0),
            ("Fuel transport and distribution", br["fuel_td"], lp0["fuel_td"], lp0["fuel_td"], lp0["fuel_td"]),
        ]
        tot = {"physical": ph["CI"], "corsia": co["LCEF"], "eu_bio": eu["I_bio"], "eu_rcf": eu["I_rcf"]}
        for name, a, b, cc, d in items:
            rows.append({"x": x, "item": name, "physical": a, "corsia": b, "eu_bio": cc, "eu_rcf": d})
        for k, col in (("physical", 1), ("corsia", 2), ("eu_bio", 3), ("eu_rcf", 4)):
            s = sum(v[col] for v in items if v[col] is not None)
            assert abs(s - tot[k]) < 1e-6, (x, k, s, tot[k])
        rows.append({"x": x, "item": "Total (model)", **tot})
        rows.append({"x": x, "item": "Allocation basis", "physical": f"jet share of liquids by energy ({jet / liq:.3f})",
                     "corsia": f"liquids plus exported power ({jet / prod:.3f} to jet)", "eu_bio": "as CORSIA", "eu_rcf": "as CORSIA"})
    pd.DataFrame(rows).to_csv(RES / "ext_ledger.csv", index=False)
    print(pd.DataFrame(rows).round(2).to_string())


PARTS = ["plant", "fate", "c14", "regime", "cl", "tea", "dense", "dominance", "composition", "convergence", "h2limit", "lightends", "ledger"]


def main():
    ap = argparse.ArgumentParser(description="Further analyses behind Supplementary Tables 11-24 and Figure 13 (results/ext_*.csv).")
    ap.add_argument("--only", default=",".join(PARTS))
    ap.add_argument("--jobs", type=int, default=0)
    ap.add_argument("--dense", type=int, default=400, help="Monte Carlo draws for the dense-grid check")
    ap.add_argument("--comp", type=int, default=500, help="draws for the correlated-composition test")
    a = ap.parse_args()
    parts = [s for s in a.only.split(",") if s]
    import os

    jobs = a.jobs or os.cpu_count() or 1
    t0 = time.time()
    with Pool(jobs) as pool:
        for part in parts:
            if part == "plant":
                plant_settings(pool)
            elif part == "fate":
                plastic_fate()
            elif part == "c14":
                c14()
            elif part == "regime":
                landfill_regime()
            elif part == "cl":
                cl_components()
            elif part == "tea":
                tea_at_limits()
            elif part == "dense":
                dense_check(pool, a.dense)
            elif part == "dominance":
                dominance(pool)
            elif part == "composition":
                correlated_composition(pool, a.comp)
            elif part == "convergence":
                require("mc_limits.npz", "sobol_evals.npz")
                convergence()
            elif part == "ledger":
                ledger()
            elif part == "lightends":
                light_ends(pool)
            elif part == "h2limit":
                require("mc_curves.npz")
                ft_h2_limited()
            else:
                raise SystemExit(f"unknown part {part}")
            print(f"{part} done  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
