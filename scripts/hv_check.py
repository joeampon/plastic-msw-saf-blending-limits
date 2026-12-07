import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np, pandas as pd
from wsaf import plant, lca, tea, feedstock as fs, uncertainty as uq, envelope as ev

US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
XS = np.round(np.arange(0, 0.901, 0.025), 3)
p0, lp0, tp0 = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()


def hhv_ar(name):
    m = fs.msw(fs.archetype(name))
    return m.hhv_dry() * (1 - m.moisture), m.lhv_ar(), m.moisture


variants = {
    "central": {},
    "inert": fs.hv_matched_overrides(),
    "wet": fs.hv_matched_overrides({"food.moisture_ar": 78.0}),
}

rows = []
for vname, ov in variants.items():
    fs.set_overrides(ov)
    h, l, m = hhv_ar("us_combusted_2018")
    hr, lr, mr = hhv_ar("us_residual_2018")
    misc = fs.archetype("us_combusted_2018")["misc_inorganic"] / sum(fs.archetype("us_combusted_2018").values())
    for arch in (US, US14):
        cases = {ccs: uq.Case(arch, MIX, ccs, p0, lp0) for ccs in (False, True)}
        cur = {ccs: uq.curve(arch, MIX, ccs, XS, p0, lp0, tp0, cost=True, case=cases[ccs]) for ccs in (False, True)}
        r0 = plant.run_case(arch, MIX, 0.0, True, p0)
        out = {
            "variant": vname,
            "archetype": arch,
            "misc_inorganic_factor": ov.get("msw.misc_inorganic_factor", 1.0),
            "food_moisture": ov.get("food.moisture_ar", 70.0),
            "misc_inorganic_share_combusted": misc,
            "HHV_ar_combusted": h,
            "LHV_ar_combusted": l,
            "moisture_combusted": m,
            "HHV_ar_residual": hr,
            "LHV_ar_residual": lr,
            "moisture_residual": mr,
            "LHV_ar_plant_feed": r0["feed"].lhv_ar(),
            "jet_GJ_per_t_dry_feed": r0["fuels_MJ"]["jet"],
            "jet_GJ_per_t_raw_MSW": r0["fuels_MJ"]["jet"] / r0["msw_raw_per_kg_dry"],
            "MFSP_x0_capture": float(cur[True]["MFSP"][0]),
            "MFSP_x0_nocapture": float(cur[False]["MFSP"][0]),
        }
        for key, ccs, thr in (
            ("CI_us_mix", True, "50%"),
            ("CI_landfill", True, "50%"),
            ("CI_none", True, "50%"),
            ("corsia_actual_lec", True, "CORSIA 10%"),
            ("corsia_actual_lec_biocredit", True, "CORSIA 10%"),
        ):
            c = cur[ccs]
            o = uq.limit_exact(cases[ccs], key, ev.threshold(thr, lp0), p0["feed_Cl_max_dry"], XS, c[key], c["Cl"])
            v, st = o["x_star"], o["status"]
            out[f"xstar|{key}|{thr}"] = v
            out[f"status|{key}|{thr}"] = st
            out[f"CI0|{key}"] = float(c[key][0])
        rows.append(out)
fs.set_overrides({})
df = pd.DataFrame(rows)
(ROOT / "results").mkdir(exist_ok=True)
df.to_csv(ROOT / "results" / "hv_check.csv", index=False, lineterminator="\n")
pd.set_option("display.width", 250)
print(df.T.to_string())
