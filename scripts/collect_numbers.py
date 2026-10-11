import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np, pandas as pd
from scipy.optimize import brentq
from wsaf import plant, lca, tea, policy, envelope as ev, feedstock as fs, params
from common import require

R = ROOT / "results"
require(
    "grid.csv",
    "envelope.csv",
    "mc_xstar.csv",
    "sobol.csv",
    "validation.csv",
    "scenarios.csv",
    "landfill_sensitivity.csv",
    "mc_curves.npz",
    "hv_check.csv",
)
G, E = pd.read_csv(R / "grid.csv"), pd.read_csv(R / "envelope.csv")
M, SB, V = pd.read_csv(R / "mc_xstar.csv"), pd.read_csv(R / "sobol.csv"), pd.read_csv(R / "validation.csv")
SC, LFS = pd.read_csv(R / "scenarios.csv"), pd.read_csv(R / "landfill_sensitivity.csv")
MC = np.load(R / "mc_curves.npz", allow_pickle=False)
fs.set_overrides({})
p0, lp, tp = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()
US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
ARCHS = [US, US14, "waw3_HIC", "waw3_UMIC", "waw3_LMIC", "waw3_LIC"]
N = {}


def g(arch, pl, ccs, x, col):
    d = G[(G.archetype == arch) & (G.plastic == pl) & (G.ccs == ccs) & np.isclose(G.x, x)]
    return float(d[col].iloc[0])


def env(arch, pl, ccs, method, target):
    d = E[
        (E.archetype == arch) & (E.plastic == pl) & (E.ccs == ccs) & (E.method == method) & (E.target == target)
    ].iloc[0]
    return {
        "x_star": float(d.x_star),
        "status": d.status,
        "x_min": None if pd.isna(d.x_min) else float(d.x_min),
        "CI_at_0": float(d.CI_at_0),
    }


def mc(arch, ccs, method, target):
    d = M[(M.archetype == arch) & (M.ccs == ccs) & (M.method == method) & (M.target == target)].iloc[0]
    return {k: float(d[k]) for k in ("p5", "p25", "p50", "p75", "p95", "P_xstar_ge_0.10", "P_meets_at_0")}


N["thresholds_g_MJ"] = {t: ev.threshold(t, lp) for t in ev.TARGETS}
N["fossil_jet_g_MJ"] = lp["baseline_corsia"]
D = int(SB.groupby("case").size().iloc[0])
N["n_uncertain_inputs"] = D
N["n_uncertain_inputs_by_file"] = SB[SB.case == SB.case.iloc[0]].file.value_counts().to_dict()
N["n_mc_draws"] = int(MC["params"].shape[0])
N["n_grid_cases"] = len(G)
status = {}
for f in (
    "process",
    "lca",
    "tea",
    "feed",
    "msw_components",
    "landfill_doc",
    "plastic_mix",
    "msw_archetypes",
    "doc",
    "polymers",
):
    for r in params.load(f):
        status[r["status"]] = status.get(r["status"], 0) + 1
N["parameter_status_counts"] = status
N["fossil_C_share"] = {
    "US_EPA": g(US, MIX, False, 0, "fossil_C_share"),
    "US_14C": g(US14, MIX, False, 0, "fossil_C_share"),
    "US_combusted_EPA": 1 - fs.msw(fs.archetype("us_combusted_2018")).bio_C,
    "measured_14C_WtE": 0.40,
    "c14_plastic_factor": fs.c14_plastic_factor(),
    **{a: g(a, MIX, False, 0, "fossil_C_share") for a in ARCHS[2:]},
}
N["msw_LHV_ar_MJ_kg"] = {
    "US_residual_feed": g(US, MIX, False, 0, "feed_LHV_ar"),
    "US_combusted_raw": fs.msw(fs.archetype("us_combusted_2018")).lhv_ar(),
    "US_residual_raw": fs.msw(fs.archetype(US)).lhv_ar(),
}
N["msw_moisture_ar"] = {
    "US_combusted_raw": fs.msw(fs.archetype("us_combusted_2018")).moisture,
    "US_residual_raw": fs.msw(fs.archetype(US)).moisture,
}
for lab, (pl, x) in {
    "MSW_only": (MIX, 0.0),
    "PE_30": ("PE", 0.3),
    "PET_30": ("PET", 0.3),
    "PS_30": ("PS", 0.3),
    "mix_30": (MIX, 0.3),
}.items():
    N[f"plant_{lab}"] = {
        c: g(US, pl, False, x, c)
        for c in (
            "carbon_eff",
            "liq_LHV_eff",
            "jet_MJ",
            "H2_CO_raw",
            "O2_kg",
            "net_power_MJ",
            "CI_none",
            "MFSP_USD_GJ",
            "fossil_C_share",
        )
    }
N["plant_MSW_only"]["breakdown_none_g_MJ"] = {
    c.replace("br_none_", ""): g(US, MIX, False, 0, c) for c in G.columns if c.startswith("br_none_")
}
N["plant_MSW_only"]["breakdown_landfill_g_MJ"] = {
    c.replace("br_landfill_", ""): g(US, MIX, False, 0, c) for c in G.columns if c.startswith("br_landfill_")
}
N["carbon_fate_MSW_only"] = {
    k: g(US, MIX, False, 0, f"C_{k}") / g(US, MIX, False, 0, "C_feed")
    for k in ("fuels_fossil", "fuels_bio", "agr_fossil", "agr_bio", "flue_fossil", "flue_bio")
}
N["x_cl_limit_mix"] = {}
for a in ARCHS:
    d = G[(G.archetype == a) & (G.plastic == MIX) & (~G.ccs)].sort_values("x")
    N["x_cl_limit_mix"][a] = (
        float(np.interp(p0["feed_Cl_max_dry"], d.Cl_dry, d.x)) if d.Cl_dry.max() > p0["feed_Cl_max_dry"] else None
    )
d = G[(G.archetype == US) & (G.plastic == "PVC") & (~G.ccs)].sort_values("x")
N["x_cl_limit_PVC"] = float(np.interp(p0["feed_Cl_max_dry"], d.Cl_dry, d.x))
N["MSW_only_CI"] = {
    f"{a}|{ccs}": {cf: g(a, MIX, ccs, 0, f"CI_{cf}") for cf in ("none", "landfill", "incineration", "us_mix")}
    for a in ARCHS
    for ccs in (False, True)
}
N["envelope"] = {}
for a in ARCHS:
    for ccs in (False, True):
        for m in E.method.unique():
            for t in ev.TARGETS:
                if not E[
                    (E.archetype == a) & (E.plastic == MIX) & (E.ccs == ccs) & (E.method == m) & (E.target == t)
                ].empty:
                    N["envelope"][f"{a}|{ccs}|{m}|{t}"] = env(a, MIX, ccs, m, t)
N["windows_min_share"] = E[E.status == "min"][
    ["archetype", "plastic", "ccs", "method", "target", "x_min", "x_star"]
].to_dict("records")
noc = E[(~E.ccs) & E.method.str.startswith("CI_") & (E.method != "CI_incineration") & (E.x_star > 0)]
N["no_capture_positive_xstar"] = noc[["archetype", "plastic", "method", "target", "x_star", "status"]].to_dict(
    "records"
)
N["mc"] = {}
for a in (US, US14):
    for ccs in (False, True):
        for m in M.method.unique():
            for t in ev.TARGETS:
                if not M[(M.archetype == a) & (M.ccs == ccs) & (M.method == m) & (M.target == t)].empty:
                    N["mc"][f"{a}|{ccs}|{m}|{t}"] = mc(a, ccs, m, t)
cases = list(MC["cases"])
for a in (US, US14):
    i = cases.index(f"{a}|{MIX}|True")
    N[f"mc_CI_us_mix_x0_{a}"] = {
        "median": float(np.median(MC["CI_us_mix"][:, i, 0])),
        "central": g(a, MIX, True, 0, "CI_us_mix"),
    }
    for ccs in (False, True):
        i = cases.index(f"{a}|{MIX}|{ccs}")
        N[f"mc_MFSP_x0_{a}_{ccs}"] = {
            "p5": float(np.percentile(MC["MFSP"][:, i, 0], 5)),
            "median": float(np.median(MC["MFSP"][:, i, 0])),
            "p95": float(np.percentile(MC["MFSP"][:, i, 0], 95)),
            "central": g(a, MIX, ccs, 0, "MFSP_USD_GJ"),
        }
N["scenarios"] = {
    f"{r.scenario}|{r.archetype}|{r.method}": {
        "x_star": float(r.x_star),
        "status": r.status,
        "label": r.label,
        "CI_at_0": float(r.CI_at_0),
    }
    for r in SC.itertuples()
}
N["landfill_sensitivity_range"] = {"min": float(LFS.x_star.min()), "max": float(LFS.x_star.max())}
N["corsia_zero_plastic"] = {
    a: {
        "default_core": 5.2 + 170.5 * g(a, MIX, False, 0, "fossil_C_share"),
        "default_net": g(a, MIX, False, 0, "corsia_default_landfill"),
        "LEC": g(a, MIX, False, 0, "corsia_default_LEC"),
        "actual_ccs_net": g(a, MIX, True, 0, "corsia_actual_landfill"),
        "actual_ccs_biocredit_net": g(a, MIX, True, 0, "corsia_actual_biocredit_landfill"),
    }
    for a in ARCHS
}
N["eu"] = {}
for a in (US, US14):
    d = G[(G.archetype == a) & (G.plastic == MIX)]
    dc = d[d.x <= (N["x_cl_limit_mix"][a] or 1) + 1e-9]
    N["eu"][a] = {
        "eligible_x0": g(a, MIX, True, 0, "eu_eligible_incineration"),
        "eligible_x20": g(a, MIX, True, 0.2, "eu_eligible_incineration"),
        "eligible_x40": g(a, MIX, True, 0.4, "eu_eligible_incineration"),
        "I_rcf_ccs_range_within_Cl": [
            float(dc[dc.ccs].eu_rcf_incineration.min()),
            float(dc[dc.ccs].eu_rcf_incineration.max()),
        ],
        "I_rcf_noccs_range_within_Cl": [
            float(dc[~dc.ccs].eu_rcf_incineration.min()),
            float(dc[~dc.ccs].eu_rcf_incineration.max()),
        ],
        "I_rcf_ccs_none_cf_min_within_Cl": float(dc[dc.ccs].eu_rcf_none.min()),
        "I_bio_ccs_max_within_Cl": float(dc[dc.ccs].eu_bio_incineration.max()),
    }
for key, mth, t in (
    ("xstar_by_polymer_landfill50_ccs", "CI_landfill", "50%"),
    ("xstar_by_polymer_corsia_ccs", "corsia_actual_landfill", "CORSIA 10%"),
    ("xstar_by_polymer_corsia_biocredit_ccs", "corsia_actual_biocredit_landfill", "CORSIA 10%"),
):
    N[key] = {f"{a}|{pl}": env(a, pl, True, mth, t)["x_star"] for a in ARCHS for pl in ("PE", "PS", "PET", "PVC", MIX)}
JET = tp["fossil_jet_price"]
JET_LO = float(next(r for r in params.load("tea") if r["name"] == "fossil_jet_price")["low"])
N["fossil_jet_price_USD_GJ"] = {"2023": JET, "2024": JET_LO}
for ccs in (False, True):
    for x in (0.0, 0.2, 0.4):
        mf, ci = g(US, MIX, ccs, x, "MFSP_USD_GJ"), g(US, MIX, ccs, x, "CI_us_mix")
        red = lp["baseline_corsia"] - ci
        N[f"cost|{ccs}|{x}"] = {
            "MFSP": mf,
            "CI_us_mix": ci,
            "abatement_USD_t": (mf - JET) / red * 1000 if red > 15 else None,
        }
N["sobol_top"] = {
    c: grp.sort_values("ST", ascending=False)
    .head(6)[["param", "S1", "S1_lo", "S1_hi", "ST", "ST_lo", "ST_hi"]]
    .to_dict("records")
    for c, grp in SB.groupby("case")
}
N["sobol_min_S1"] = float(SB.S1.min())
HV = pd.read_csv(R / "hv_check.csv")
N["hv_check"] = HV.to_dict("records")
N["hv_reference_MJ_kg"] = {
    "GHGRP_default_HHV": fs.GHGRP_MSW_HHV,
    "EIA2007_composite_2005_HHV": 11.73 * 1055.056 / 907.18474,
    "DOE2019_range_HHV": [10 * 1055.056 / 907.18474, 13 * 1055.056 / 907.18474],
}
N["validation"] = V[["test", "quantity", "model", "reference"]].to_dict("records")
_pp, _lp = plant.load_process_params(), lca.load_lca_params()
_lp0 = dict(_lp)
_lp0["lf_count_storage"] = 0.0
N["landfill_convention"] = {}
for _a in (US, US14):
    _r = plant.run_case(_a, MIX, 0.0, True, _pp)
    _s = lambda k, m: SC[(SC.scenario == k) & (SC.archetype == _a) & (SC.method == m)].x_star.iloc[0]
    N["landfill_convention"][_a] = {
        "credit_x0_storage_counted_g_MJ": lca.carbon_intensity(_r, _lp, "landfill")["breakdown_g_per_MJ"][
            "counterfactual_credit"
        ],
        "credit_x0_storage_not_counted_g_MJ": lca.carbon_intensity(_r, _lp0, "landfill")["breakdown_g_per_MJ"][
            "counterfactual_credit"
        ],
        "xstar_landfill_50_ccs_storage_counted": _s("base", "CI_landfill"),
        "xstar_landfill_50_ccs_storage_not_counted": _s("lf_nostorage", "CI_landfill"),
        "xstar_corsia_ccs_storage_counted": _s("base", "corsia_actual_landfill"),
        "xstar_corsia_ccs_storage_not_counted": _s("lf_nostorage", "corsia_actual_landfill"),
        "source": "results/scenarios.csv (scenario lf_nostorage) and plant.run_case + lca.carbon_intensity with lf_count_storage = 0",
    }
_lpA = dict(_lp)
_lpA["lf_storage_all_bioC"] = 1.0
for _a in (US, US14):
    _r = plant.run_case(_a, MIX, 0.0, True, _pp)
    _s = lambda k, m: SC[(SC.scenario == k) & (SC.archetype == _a) & (SC.method == m)].x_star.iloc[0]
    N["landfill_convention"][_a].update(
        {
            "credit_x0_storage_allC_g_MJ": lca.carbon_intensity(_r, _lpA, "landfill")["breakdown_g_per_MJ"][
                "counterfactual_credit"
            ],
            "xstar_landfill_50_ccs_storage_allC": _s("lf_storage_allC", "CI_landfill"),
            "xstar_usmix_50_ccs_storage_allC": _s("lf_storage_allC", "CI_us_mix"),
        }
    )
_fp = fs.load_feed_params()
N["chlorine"] = {
    "organic_Cl_wt_pct_dry": _fp["msw.organic_Cl"],
    "US_combusted_raw_Cl_dry": fs.msw(fs.archetype("us_combusted_2018")).dry["Cl"],
    "US_residual_feed_Cl_dry": g(US, MIX, False, 0, "Cl_dry"),
    "US14_residual_feed_Cl_dry": g(US14, MIX, False, 0, "Cl_dry"),
    "added_plastic_Cl_dry": fs.added_plastic(MIX).dry["Cl"],
}
for a in (US, US14):
    _xc = N["x_cl_limit_mix"][a] or 0.9
    vals = {}
    for ccs in (False, True):
        xs_ = [x for x in np.round(np.arange(0, 0.901, 0.025), 3) if x <= _xc + 1e-9] + [_xc]
        o = [
            policy.eu(plant.run_case(a, MIX, float(x), ccs, _pp), _lp, _pp, "incineration", ex_use="broad") for x in xs_
        ]
        vals[ccs] = {
            "I_rcf_range_within_Cl": [min(v["I_rcf"] for v in o), max(v["I_rcf"] for v in o)],
            "eligible_min_within_Cl": min(v["eligible_share"] for v in o),
            "eligible_max_within_Cl": max(v["eligible_share"] for v in o),
        }
    N["eu"][a]["broad_ex_use"] = {"capture": vals[True], "no_capture": vals[False]}
    E_ = N["eu"][a]
    for ccs in (True, False):
        v = policy.eu(plant.run_case(a, MIX, float(_xc), ccs, _pp), _lp, _pp, "incineration")
        k = "I_rcf_ccs_range_within_Cl" if ccs else "I_rcf_noccs_range_within_Cl"
        E_[k] = [min(E_[k][0], v["I_rcf"]), max(E_[k][1], v["I_rcf"])]
        if ccs:
            E_["I_bio_ccs_max_within_Cl"] = max(E_["I_bio_ccs_max_within_Cl"], v["I_bio"])
for ccs in (False, True):
    for x in (0.0, 0.2, 0.4):
        d_ = N[f"cost|{ccs}|{x}"]
        red = lp["baseline_corsia"] - d_["CI_us_mix"]
        d_["abatement_USD_t_2024_price"] = (d_["MFSP"] - JET_LO) / red * 1000 if red > 15 else None
        _r = plant.run_case(US, MIX, x, ccs, _pp)
        _tpf = dict(tp, glass_disposal_fee=-tp["tipping_fee"])
        _full = tea.mfsp(_r, _tpf)["MFSP_USD_GJ"]
        d_["MFSP_no_tipping_fee"] = tea.mfsp(_r, dict(_tpf, tipping_fee=0.0))["MFSP_USD_GJ"]
        d_["tipping_fee_contribution"] = _full - d_["MFSP_no_tipping_fee"]
        d_["metal_credit_contribution"] = _full - tea.mfsp(_r, dict(_tpf, metal_credit=0.0))["MFSP_USD_GJ"]
_ref = 22.55 / (34.47 + 37.11 + 22.55 + 2.59)


def _gap(hl):
    gg = plant.run_case(US, MIX, 0.0, False, dict(_pp, heat_loss_frac=hl))["syngas"]
    return gg["CO2"] / sum(gg[k] for k in ("H2", "CO", "CO2", "CH4")) - _ref


_hl = brentq(_gap, _pp["heat_loss_frac"], 0.30, xtol=1e-5)
_pc = dict(_pp, heat_loss_frac=_hl)
_gc = plant.run_case(US, MIX, 0.0, False, _pc)["syngas"]
_tc = sum(_gc[k] for k in ("H2", "CO", "CO2", "CH4"))
N["gas_commercial"] = {
    "heat_loss_frac": _hl,
    "CO_H2_dry_pct": 100 * (_gc["H2"] + _gc["CO"]) / _tc,
    "CO_H2_dry_pct_reference": 100 * (34.47 + 37.11) / (34.47 + 37.11 + 22.55 + 2.59),
    "jet_MJ_x0": plant.run_case(US, MIX, 0.0, True, _pc)["fuels_MJ"]["jet"],
    "jet_MJ_x0_central": plant.run_case(US, MIX, 0.0, True, _pp)["fuels_MJ"]["jet"],
    "MFSP_ccs_x0": tea.mfsp(plant.run_case(US, MIX, 0.0, True, _pc), tp)["MFSP_USD_GJ"],
    "xstar": {f"{r.archetype}|{r.method}": float(r.x_star) for r in SC[SC.scenario == "gas_commercial"].itertuples()},
    "status": {f"{r.archetype}|{r.method}": r.status for r in SC[SC.scenario == "gas_commercial"].itertuples()},
}
(R / "numbers.json").write_text(json.dumps(N, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print("numbers.json:", len(json.dumps(N, default=float)) // 1000, "kB")
