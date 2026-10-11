from __future__ import annotations
import numpy as np
from scipy.stats import qmc
from . import params, plant, lca, tea, policy, feedstock as fs

FILES = {
    "process": plant.load_process_params,
    "lca": lca.load_lca_params,
    "tea": tea.load_tea_params,
    "feed": fs.load_feed_params,
}


def ranged():
    out = []
    for f in FILES:
        for r in params.load(f):
            try:
                lo, hi, v = float(r["low"]), float(r["high"]), float(r["value"])
            except (TypeError, ValueError, KeyError):
                continue
            if hi > lo:
                out.append((f, r["name"], lo, min(max(v, lo), hi), hi))
    return out


def tri_ppf(u, lo, mode, hi):
    c = (mode - lo) / (hi - lo)
    return np.where(u < c, lo + np.sqrt(u * (hi - lo) * (mode - lo)), hi - np.sqrt((1 - u) * (hi - lo) * (hi - mode)))


def to_values(U, spec):
    return np.column_stack([tri_ppf(U[:, j], lo, m, hi) for j, (_, _, lo, m, hi) in enumerate(spec)])


def param_sets(row, spec):
    ov = {f: {} for f in FILES}
    for j, (f, name, *_rest) in enumerate(spec):
        ov[f][name] = float(row[j])
    fs.set_overrides(FILES["feed"](ov["feed"]))
    return FILES["process"](ov["process"]), FILES["lca"](ov["lca"]), FILES["tea"](ov["tea"])


def curve(arch, plastic, ccs, xs, p, lp, tp, cfs=("none", "landfill", "incineration", "us_mix"), cost=False):
    out = {f"CI_{cf}": [] for cf in cfs}
    out.update(
        {
            "corsia_actual_lec": [],
            "corsia_actual_lec_biocredit": [],
            "corsia_default_lec": [],
            "eu_eligible": [],
            "Cl": [],
            "MFSP": [],
        }
    )
    for x in xs:
        r = plant.run_case(arch, plastic, float(x), ccs, p)
        for cf in cfs:
            out[f"CI_{cf}"].append(lca.carbon_intensity(r, lp, cf)["CI"])
        out["corsia_actual_lec"].append(policy.corsia(r, lp, "landfill", "actual")["LCEF"])
        out["corsia_actual_lec_biocredit"].append(
            policy.corsia(r, lp, "landfill", "actual", ccs_bio_credit=True)["LCEF"]
        )
        out["corsia_default_lec"].append(policy.corsia(r, lp, "landfill", "default")["LCEF"])
        out["eu_eligible"].append(policy.eu(r, lp, p, "incineration")["eligible_share"])
        out["Cl"].append(r["feed"].dry["Cl"])
        out["MFSP"].append(tea.mfsp(r, tp)["MFSP_USD_GJ"] if cost else np.nan)
    return {k: np.asarray(v) for k, v in out.items()}


def x_star(xs, ci, thr, cl=None, cl_max=None, detail=False):
    xs, ci = np.asarray(xs, float), np.asarray(ci, float)
    if cl is not None and cl_max is not None:
        cl = np.asarray(cl, float)
        okc = cl <= cl_max
        if not okc[0]:
            return (0.0, "chlorine", 0.0) if detail else (0.0, "chlorine")
        if okc.all():
            x_cl = xs[-1]
        else:
            i = int(np.argmin(okc))
            x_cl = float(np.interp(cl_max, [cl[i - 1], cl[i]], [xs[i - 1], xs[i]]))
    else:
        x_cl = np.inf
    ok = ci <= thr
    x_min = 0.0
    if not ok[0]:
        if not ok.any():
            return (0.0, "none", np.nan) if detail else (0.0, "none")
        j = int(np.argmax(ok))
        x_min = float(np.interp(thr, [ci[j], ci[j - 1]], [xs[j], xs[j - 1]])) if ci[j - 1] != ci[j] else float(xs[j])
        if x_min >= x_cl:
            return (0.0, "none", x_min) if detail else (0.0, "none")
        rest = ok[j:]
        if rest.all():
            xg = float(xs[-1])
        else:
            i = j + int(np.argmin(rest))
            xg = float(np.interp(thr, [ci[i - 1], ci[i]], [xs[i - 1], xs[i]]))
        st = "min"
    elif ok.all():
        xg, st = float(xs[-1]), "all"
    else:
        i = int(np.argmin(ok))
        xg, st = float(np.interp(thr, [ci[i - 1], ci[i]], [xs[i - 1], xs[i]])), "cross"
    if x_cl < xg:
        xg, st = float(x_cl), ("chlorine" if st != "min" else "min")
    return (xg, st, x_min) if detail else (xg, st)


def x_star_eq20(xs, ci, thr, cl=None, cl_max=None):
    v, st = x_star(xs, ci, thr, cl, cl_max)
    return 0.0 if st == "min" else v


def saltelli(n, d, seed=0):
    s = qmc.Sobol(2 * d, scramble=True, seed=seed).random(n)
    A, B = s[:, :d], s[:, d:]
    AB = np.repeat(A[None, :, :], d, axis=0)
    for i in range(d):
        AB[i, :, i] = B[:, i]
    return A, B, AB


def sobol_indices(fA, fB, fAB):
    var = np.var(np.concatenate([fA, fB]), ddof=1)
    S1 = np.mean(fB[None, :] * (fAB - fA[None, :]), axis=1) / var
    ST = 0.5 * np.mean((fA[None, :] - fAB) ** 2, axis=1) / var
    return S1, ST, var
