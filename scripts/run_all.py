import os, sys, time, argparse, hashlib, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np, pandas as pd
from multiprocessing import Pool
from wsaf import plant, lca, tea, policy, params, envelope as ev, uncertainty as uq, feedstock as fs

RES = ROOT / "results"
ARCHS = ["us_residual_2018", "us_residual_2018_14C", "waw3_HIC", "waw3_UMIC", "waw3_LMIC", "waw3_LIC"]
PLASTICS = ["PE", "PP", "PS", "PET", "PVC", "us_residual_2018"]
CFS = ["none", "landfill", "incineration", "us_mix"]
XS = np.round(np.arange(0, 0.901, 0.025), 3)
US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
fs.set_overrides({})
p0, lp0, tp0 = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()
T = {t: ev.threshold(t, lp0) for t in ev.TARGETS}


def grid_row(a, pl, ccs, x, p, lp, tp, cost=True):
    r = plant.run_case(a, pl, float(x), ccs, p)
    e, c = r["energy"], r["carbon"]
    liq = sum(r["fuels_MJ"].values())
    d = {
        "archetype": a,
        "plastic": pl,
        "ccs": ccs,
        "x": float(x),
        "fossil_C_share": 1 - r["feed"].bio_C,
        "Cl_dry": r["feed"].dry["Cl"],
        "feed_LHV_dry": e["feed_lhv_dry"],
        "feed_LHV_ar": r["feed"].lhv_ar(),
        "moisture_ar": r["feed"].moisture,
        "O2_kg": e["O2_kg"],
        "steam_kg": r["gasifier_steam_kg"],
        "cge": e["cge"],
        "H2_CO_raw": r["H2_CO_raw"],
        "wgs_shift_mol": r["wgs_shift_mol"],
        "carbon_eff": r["carbon_eff_liquids"],
        "liq_LHV_eff": liq / e["feed_lhv_dry"],
        "jet_MJ": r["fuels_MJ"]["jet"],
        "naphtha_MJ": r["fuels_MJ"]["naphtha"],
        "diesel_MJ": r["fuels_MJ"]["diesel"],
        "net_power_MJ": e["net_power"],
        "gross_power_MJ": e["gross_power"],
        "C_feed": c["feed"],
        "C_fuels_fossil": c["fossil"]["fuels"],
        "C_fuels_bio": c["biogenic"]["fuels"],
        "C_agr_fossil": c["fossil"]["agr"],
        "C_agr_bio": c["biogenic"]["agr"],
        "C_flue_fossil": c["fossil"]["flue"],
        "C_flue_bio": c["biogenic"]["flue"],
        "C_closure": c["closure"],
    }
    if cost:
        m = tea.mfsp(r, tp)
        d.update(
            {
                "MFSP_USD_GJ": m["MFSP_USD_GJ"],
                "TCI_MUSD": m["TCI_MUSD"],
                "opex_MUSD_yr": m["opex_MUSD_yr"],
                "jet_GJ_yr": m["jet_GJ_yr"],
            }
        )
    for cf in CFS:
        o = lca.carbon_intensity(r, lp, cf)
        d[f"CI_{cf}"] = o["CI"]
        if cf in ("none", "landfill"):
            for k, v in o["breakdown_g_per_MJ"].items():
                d[f"br_{cf}_{k}"] = v
    for m_ in ("default", "actual"):
        for cf in ("none", "landfill"):
            o = policy.corsia(r, lp, cf, m_)
            d[f"corsia_{m_}_{cf}"] = o["LCEF"]
        d[f"corsia_{m_}_LEC"] = o["LEC"]
    for cf in ("none", "landfill"):
        d[f"corsia_actual_biocredit_{cf}"] = policy.corsia(r, lp, cf, "actual", ccs_bio_credit=True)["LCEF"]
    for cf in ("none", "incineration"):
        o = policy.eu(r, lp, p, cf)
        d[f"eu_bio_{cf}"], d[f"eu_rcf_{cf}"], d[f"eu_eligible_{cf}"] = o["I_bio"], o["I_rcf"], o["eligible_share"]
    d["eu_bio_energy_share"] = o["bio_energy_share"]
    return d


def grid_task(args_):
    a, pl, ccs = args_
    fs.set_overrides({})
    return [grid_row(a, pl, ccs, x, p0, lp0, tp0) for x in XS]


METHODS = [f"CI_{cf}" for cf in CFS] + [
    "corsia_actual_landfill",
    "corsia_default_landfill",
    "corsia_actual_none",
    "corsia_default_none",
    "corsia_actual_biocredit_landfill",
    "corsia_actual_biocredit_none",
]


def envelope_rows(g, keys, thr_map, clmax):
    out = []
    g = g.sort_values("x")
    for mth in METHODS:
        if mth not in g:
            continue
        for t, thr in thr_map.items():
            if mth.startswith("corsia") and t not in ("CORSIA 10%", "50%"):
                continue
            xs_c, st_c, _ = uq.x_star(g.x.values, g[mth].values, thr, detail=True)
            xs_, st_, xm_ = uq.x_star(g.x.values, g[mth].values, thr, g.Cl_dry.values, clmax, detail=True)
            out.append(
                {
                    **keys,
                    "method": mth,
                    "target": t,
                    "threshold": thr,
                    "x_star": xs_,
                    "status": st_,
                    "x_min": xm_,
                    "x_star_carbon_only": xs_c,
                    "status_carbon_only": st_c,
                    "CI_at_0": float(g[mth].values[0]),
                }
            )
    return out


def _hl_commercial():
    from scipy.optimize import brentq

    ref = 22.55 / (34.47 + 37.11 + 22.55 + 2.59)

    def gap(hl):
        g = plant.run_case(US, MIX, 0.0, False, dict(p0, heat_loss_frac=hl))["syngas"]
        return g["CO2"] / sum(g[k] for k in ("H2", "CO", "CO2", "CH4")) - ref

    return brentq(gap, p0["heat_loss_frac"], 0.30, xtol=1e-5)


HL_COMMERCIAL = _hl_commercial()

SCEN = [
    ("base", "Central case", {}, {}, False),
    ("grid_clean", "Clean grid (0.10 kg CO2e/kWh)", {}, {"grid_EF": 0.10}, False),
    ("grid_coal", "Coal-heavy grid (0.70 kg CO2e/kWh)", {}, {"grid_EF": 0.70}, False),
    ("cl_06", "Chlorine cap 0.6 wt%", {"feed_Cl_max_dry": 0.006}, {}, False),
    ("cl_15", "Chlorine cap 1.5 wt%", {"feed_Cl_max_dry": 0.015}, {}, False),
    ("lf_minimal", "Landfill: minimal gas collection", {}, {"lf_collection": 1}, False),
    ("lf_active", "Landfill: active gas collection", {}, {"lf_collection": 3}, False),
    ("lf_ipcc", "Landfill: IPCC bulk decay (DOCf 0.5)", {}, {"lf_material_DOCf": 0.0}, False),
    ("lf_nostorage", "Landfill carbon storage not counted", {}, {"lf_count_storage": 0.0}, False),
    (
        "lf_storage_allC",
        "Landfill: all undecomposed biogenic carbon counted as stored",
        {},
        {"lf_storage_all_bioC": 1.0},
        False,
    ),
    ("lf_nopower", "No power from landfill gas", {}, {"lf_capture_energy_eff": 0.0}, False),
    (
        "lf_dumpsite",
        "Unmanaged dumpsite (MCF 0.8, no gas capture)",
        {},
        {"lf_MCF": 0.8, "lec_MCF": 0.8, "lf_collection": 0, "lf_OX": 0.0},
        False,
    ),
    ("wgs_m100", "WGS approach −100 K", {"wgs_approach": -100.0}, {}, False),
    ("wgs_p100", "WGS approach +100 K", {"wgs_approach": 100.0}, {}, False),
    (
        "ref_t22",
        "Refinery: de Klerk Table 22 design",
        {"ref_jet": 0.570, "ref_gasoline": 0.196, "ref_lpg_fuelgas": 0.188},
        {},
        False,
    ),
    ("ref_diesel", "Refinery keeps 12 % diesel", {"ref_diesel": 0.12}, {}, False),
    ("agr_090", "AGR removes 90 % of CO2", {"agr_CO2_removal": 0.90}, {}, False),
    ("ftconv_060", "FT CO conversion 60 %", {"ft_CO_conv": 0.60}, {}, False),
    ("ftconv_085", "FT CO conversion 85 %", {"ft_CO_conv": 0.85}, {}, False),
    ("bio_ccs_credit", "CORSIA: stored biogenic CO2 credited", {}, {}, True),
    (
        "cl_org_low",
        "Chlorine of non-plastic MSW 0.24 wt% (30 % of MSW chlorine)",
        {},
        {},
        False,
        {"msw.organic_Cl": 0.24},
    ),
    (
        "cl_org_high",
        "Chlorine of non-plastic MSW 0.83 wt% (60 % of MSW chlorine)",
        {},
        {},
        False,
        {"msw.organic_Cl": 0.83},
    ),
    (
        "gas_commercial",
        "Gasifier calibrated to the commercial MSW gasifier (heat loss raised to match its CO2 share)",
        {"heat_loss_frac": HL_COMMERCIAL},
        {},
        False,
    ),
    ("hv_inert", "MSW heating value at GHGRP default (more fines)", {}, {}, False, fs.hv_matched_overrides()),
    (
        "hv_wet",
        "MSW heating value at GHGRP default (wetter, more fines)",
        {},
        {},
        False,
        fs.hv_matched_overrides({"food.moisture_ar": 78.0}),
    ),
]
SCEN_CASES = [
    (US, "CI_us_mix", "50%"),
    (US14, "CI_us_mix", "50%"),
    (US, "CI_landfill", "50%"),
    (US14, "CI_landfill", "50%"),
    (US, "corsia_actual_landfill", "CORSIA 10%"),
    (US14, "corsia_actual_landfill", "CORSIA 10%"),
]
LF_SCEN = ["base", "lf_ipcc", "lf_minimal", "lf_active", "lf_nostorage", "lf_storage_allC", "lf_nopower", "lf_dumpsite"]


def scen_task(sc):
    key, lab, po, lo, bio = sc[:5]
    fs.set_overrides(sc[5] if len(sc) > 5 else {})
    p, lp = dict(p0, **po), dict(lp0, **lo)
    out = []
    for a in ARCHS if key in LF_SCEN else (US, US14):
        rows = []
        for x in XS:
            r = plant.run_case(a, MIX, float(x), True, p)
            rows.append(
                {
                    "x": x,
                    "Cl_dry": r["feed"].dry["Cl"],
                    "CI_us_mix": lca.carbon_intensity(r, lp, "us_mix")["CI"],
                    "CI_landfill": lca.carbon_intensity(r, lp, "landfill")["CI"],
                    "corsia_actual_landfill": policy.corsia(r, lp, "landfill", "actual", ccs_bio_credit=bio)["LCEF"],
                }
            )
        g = pd.DataFrame(rows)
        cases = [c for c in SCEN_CASES if c[0] == a] or [(a, "CI_landfill", "50%")]
        for _, mth, t in cases:
            v, st, xm = uq.x_star(
                g.x.values, g[mth].values, ev.threshold(t, lp), g.Cl_dry.values, p["feed_Cl_max_dry"], detail=True
            )
            out.append(
                {
                    "scenario": key,
                    "label": lab,
                    "archetype": a,
                    "method": mth,
                    "target": t,
                    "x_star": v,
                    "status": st,
                    "x_min": xm,
                    "CI_at_0": float(g[mth].values[0]),
                }
            )
    return out


spec = uq.ranged()
D = len(spec)
XMC = np.round(np.arange(0, 0.901, 0.05), 3)
MC_CASES = [(a, MIX, ccs) for a in (US, US14) for ccs in (False, True)]


def mc_one(row):
    p, lp, tp = uq.param_sets(row, spec)
    out = []
    for a, pl, ccs in MC_CASES:
        c = uq.curve(a, pl, ccs, XMC, p, lp, tp, cost=True)
        out.append((c, p["feed_Cl_max_dry"], {t: ev.threshold(t, lp) for t in ev.TARGETS}))
    return out


SOB_CASES = [
    (US, "CI_landfill", "50%"),
    (US, "CI_us_mix", "50%"),
    (US14, "CI_us_mix", "50%"),
    (US14, "corsia_actual_lec", "CORSIA 10%"),
]
XS_S = np.round(np.arange(0, 0.901, 0.05), 3)


def sob_one(row):
    p, lp, tp = uq.param_sets(row, spec)
    res, cache = [], {}
    for a, k, t in SOB_CASES:
        if a not in cache:
            cache[a] = uq.curve(a, MIX, True, XS_S, p, lp, tp, cost=False)
        c = cache[a]
        res.append(uq.x_star_eq20(XS_S, c[k], ev.threshold(t, lp), c["Cl"], p["feed_Cl_max_dry"]))
    return res


def _quiet_worker():
    signal.signal(signal.SIGINT, signal.SIG_IGN)


ORDER = ["grid", "envelope", "scenarios", "mc", "sobol"]


def main():
    ap = argparse.ArgumentParser(description="Plant grid, blending limits, scenarios, Monte Carlo and Sobol analyses.")
    ap.add_argument("--mc", type=int, default=2000, help="Monte Carlo draws, at least 2 (article: 2000)")
    ap.add_argument("--sobol", type=int, default=1024, help="Saltelli base sample size, a power of 2 (article: 1024)")
    ap.add_argument(
        "--only", default=",".join(ORDER), help="comma-separated parts to run (default: all of " + ",".join(ORDER) + ")"
    )
    ap.add_argument("--jobs", type=int, default=0, help="worker processes (default: all cores)")
    args = ap.parse_args()
    steps = {s.strip() for s in args.only.split(",") if s.strip()}
    unknown = steps - set(ORDER)
    if unknown:
        ap.error(f"unknown step(s) in --only: {', '.join(sorted(unknown))}; choose from {','.join(ORDER)}")
    if "mc" in steps and args.mc < 2:
        ap.error("--mc must be at least 2")
    if "sobol" in steps and (args.sobol < 2 or args.sobol & (args.sobol - 1)):
        ap.error("--sobol must be a power of 2 (for example 64 or 1024)")
    jobs = args.jobs if args.jobs > 0 else (os.cpu_count() or 1)
    if sys.platform == "win32":
        jobs = min(jobs, 60)
    RES.mkdir(exist_ok=True)
    t0 = time.time()

    def log(msg):
        print(msg, flush=True)
        with open(RES / "run_all.log", "a", encoding="utf-8", newline="\n") as fh:
            fh.write(msg + "\n")

    sizes = (f" --mc {args.mc}" if "mc" in steps else "") + (f" --sobol {args.sobol}" if "sobol" in steps else "")
    log(
        f"run_all.py --only {','.join(s for s in ORDER if s in steps)}{sizes} --jobs {jobs} ({time.strftime('%Y-%m-%d %H:%M')})"
    )
    if "grid" in steps:
        tasks = [(a, pl, ccs) for a in ARCHS for pl in PLASTICS for ccs in (False, True)]
        with Pool(jobs, initializer=_quiet_worker) as pool:
            rows = [r for block in pool.map(grid_task, tasks) for r in block]
        grid = pd.DataFrame(rows)
        if grid.C_closure.abs().max() >= 1e-8:
            raise RuntimeError("carbon closure failed in the grid")
        grid.to_csv(RES / "grid.csv", index=False, lineterminator="\n")
        log(f"grid {len(grid)} rows  {time.time() - t0:.0f}s")

    if "envelope" in steps:
        if not (RES / "grid.csv").exists():
            raise SystemExit("results/grid.csv is missing: run the grid step first (--only grid,envelope)")
        grid = pd.read_csv(RES / "grid.csv")
        env = []
        for (a, pl, ccs), g in grid.groupby(["archetype", "plastic", "ccs"]):
            env += envelope_rows(g, {"archetype": a, "plastic": pl, "ccs": ccs}, T, p0["feed_Cl_max_dry"])
        env = pd.DataFrame(env)
        env.to_csv(RES / "envelope.csv", index=False, lineterminator="\n")
        log(f"envelope {len(env)} rows  {time.time() - t0:.0f}s")

    if "scenarios" in steps:
        with Pool(jobs, initializer=_quiet_worker) as pool:
            sc = pd.DataFrame([r for block in pool.map(scen_task, SCEN) for r in block])
        sc.to_csv(RES / "scenarios.csv", index=False, lineterminator="\n")
        lfs = sc[(sc.scenario.isin(LF_SCEN)) & (sc.method == "CI_landfill") & (sc.target == "50%")]
        lfs.to_csv(RES / "landfill_sensitivity.csv", index=False, lineterminator="\n")
        log(f"scenarios {len(sc)} rows  {time.time() - t0:.0f}s")

    if "mc" in steps:
        rng = np.random.default_rng(42)
        U = rng.random((args.mc, D))
        V = uq.to_values(U, spec)
        with Pool(jobs, initializer=_quiet_worker) as pool:
            mc = pool.map(mc_one, list(V), chunksize=20)
        keys = list(mc[0][0][0].keys())
        arr = {k: np.array([[s[i][0][k] for i in range(len(MC_CASES))] for s in mc]) for k in keys}
        clmax = np.array([s[0][1] for s in mc])
        thr = {t: np.array([s[0][2][t] for s in mc]) for t in ev.TARGETS}
        np.savez_compressed(
            RES / "mc_curves.npz",
            x=XMC,
            cases=np.array([f"{a}|{pl}|{ccs}" for a, pl, ccs in MC_CASES]),
            params=V,
            names=np.array([f"{f}:{n}" for f, n, *_ in spec]),
            clmax=clmax,
            **{f"thr_{t}": thr[t] for t in thr},
            **arr,
        )
        xs_rows = []
        for i, (a, pl, ccs) in enumerate(MC_CASES):
            for k in [k for k in keys if k.startswith(("CI_", "corsia_"))]:
                for t in ev.TARGETS:
                    if k.startswith("corsia") and t not in ("CORSIA 10%", "50%"):
                        continue
                    v = np.array(
                        [
                            uq.x_star_eq20(XMC, arr[k][n, i], thr[t][n], arr["Cl"][n, i], clmax[n])
                            for n in range(args.mc)
                        ]
                    )
                    q = np.percentile(v, [5, 25, 50, 75, 95])
                    xs_rows.append(
                        {
                            "archetype": a,
                            "plastic": pl,
                            "ccs": ccs,
                            "method": k,
                            "target": t,
                            "p5": q[0],
                            "p25": q[1],
                            "p50": q[2],
                            "p75": q[3],
                            "p95": q[4],
                            "mean": float(np.mean(v)),
                            "P_xstar_ge_0.10": float(np.mean(v >= 0.10)),
                            "P_meets_at_0": float(np.mean(arr[k][:, i, 0] <= thr[t])),
                        }
                    )
        pd.DataFrame(xs_rows).to_csv(RES / "mc_xstar.csv", index=False, lineterminator="\n")
        log(f"Monte Carlo N={args.mc} D={D}  {time.time() - t0:.0f}s")

    if "sobol" in steps:
        A, B, AB = uq.saltelli(args.sobol, D, seed=11)
        allV = uq.to_values(np.concatenate([A, B, AB.reshape(-1, D)]), spec)
        ck = RES / "sobol_parts"
        ck.mkdir(exist_ok=True)
        h = hashlib.sha1(np.ascontiguousarray(allV).tobytes())
        for f in sorted((ROOT / "src").rglob("*.py")) + sorted((ROOT / "data").rglob("*.csv")) + [Path(__file__)]:
            h.update(f.read_bytes())
        tag = f"N{args.sobol}_D{D}_" + h.hexdigest()[:10]
        for f in ck.glob("*.npy"):
            if not f.name.startswith(tag) or f.name.endswith(".tmp.npy"):
                f.unlink()
        saved = len(list(ck.glob(f"{tag}_*.npy")))
        if saved:
            log(f"  resuming the Sobol step: {saved} saved block(s) found")
        blocks, block_size = [], 4096
        with Pool(jobs, initializer=_quiet_worker) as pool:
            for b0 in range(0, len(allV), block_size):
                f = ck / f"{tag}_{b0:07d}.npy"
                if f.exists():
                    blocks.append(np.load(f))
                    continue
                part = np.array(pool.map(sob_one, list(allV[b0 : b0 + block_size]), chunksize=32))
                tmp = f.with_name(f.stem + ".tmp.npy")
                np.save(tmp, part)
                os.replace(tmp, f)
                blocks.append(part)
                log(f"  sobol block {b0 // block_size + 1}/{-(-len(allV) // block_size)}  {time.time() - t0:.0f}s")
        fs_ = np.concatenate(blocks)
        n = args.sobol
        sob = []
        for j, (a, k, t) in enumerate(SOB_CASES):
            f = fs_[:, j]
            fA, fB, fAB = f[:n], f[n : 2 * n], f[2 * n :].reshape(D, n)
            S1, ST, var = uq.sobol_indices(fA, fB, fAB)
            b1, bT = [], []
            rb = np.random.default_rng(3)
            for _ in range(500):
                idx = rb.integers(0, n, n)
                s1b, stb, _v = uq.sobol_indices(fA[idx], fB[idx], fAB[:, idx])
                b1.append(s1b)
                bT.append(stb)
            l1, h1 = np.percentile(b1, [2.5, 97.5], axis=0)
            lT, hT = np.percentile(bT, [2.5, 97.5], axis=0)
            for i, (fl, name, *_r) in enumerate(spec):
                sob.append(
                    {
                        "case": f"{a}|{k}|{t}",
                        "file": fl,
                        "param": name,
                        "S1": S1[i],
                        "S1_lo": l1[i],
                        "S1_hi": h1[i],
                        "ST": ST[i],
                        "ST_lo": lT[i],
                        "ST_hi": hT[i],
                        "var": var,
                        "mean_xstar": float(np.mean(np.concatenate([fA, fB]))),
                    }
                )
        pd.DataFrame(sob).to_csv(RES / "sobol.csv", index=False, lineterminator="\n")
        for f in ck.glob(f"{tag}_*.npy"):
            f.unlink()
        if not any(ck.iterdir()):
            ck.rmdir()
        log(f"Sobol N={n} D={D} runs={len(allV)}  {time.time() - t0:.0f}s")

    params.require_verified()
    params.require_all_verified()
    log(f"input check passed; assumptions and derived values in use: {len(params.assumptions_in_use())}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nInterrupted. Run the same command again: the Sobol step resumes from its saved blocks.")
