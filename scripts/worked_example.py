import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np
from wsaf import plant, lca, policy, feedstock as fs, uncertainty as uq, envelope as ev, landfill as lf

ARCH, MIX, CCS, METHOD, TARGET = "us_residual_2018", "us_residual_2018", True, "CI_landfill", "50%"
MCO2, MC = 44.009, 12.011
fs.set_overrides({})
p, lp = plant.load_process_params(), lca.load_lca_params()
thr = ev.threshold(TARGET, lp)
XS = np.round(np.arange(0, 0.901, 0.025), 3)
out = {"case": f"{ARCH} + US resin mix, capture={CCS}, {METHOD}, target {ev.REDUCTION_LABEL[TARGET]} (<= {thr:.1f} g CO2e/MJ)"}
lines = []


def say(s=""):
    lines.append(s)
    print(s)


def step(x):
    r = plant.run_case(ARCH, MIX, x, CCS, p)
    f, c, e, mj = r["feed"], r["carbon"], r["energy"], r["fuels_MJ"]
    liq, jet = sum(mj.values()), mj["jet"]
    ci = lca.carbon_intensity(r, lp, "landfill")
    br = ci["breakdown_g_per_MJ"]
    em, cap, stored = lca._landfill_ch4_kg_per_kg_wet_msw(ARCH, lp)
    g_lf = {
        "MSW collection credited back": r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000,
        "plastic: MSW collection credited back": r["plastic_ar_per_kg_dry"] * lp["msw_collection"] / 1000,
        "landfill CH4 emitted x GWP": r["msw_raw_per_kg_dry"] * em * lp["gwp_ch4_bio"],
        "power from landfill gas (credit to landfill)": -r["msw_raw_per_kg_dry"] * cap * 50.0 * lp["lf_capture_energy_eff"] / 3.6 * lp["grid_EF"],
        "biogenic carbon stored in landfill": -r["msw_raw_per_kg_dry"] * stored * lp.get("lf_count_storage", 1.0),
        "landfill operation (MSW)": r["msw_raw_per_kg_dry"] * lp["lf_operation"] / 1000,
        "landfill operation (plastic)": r["plastic_ar_per_kg_dry"] * lp["lf_operation"] / 1000,
    }
    gamma = sum(g_lf.values())
    gamma_model = lca.counterfactual_kg(r, "landfill", lp)
    return {
        "x": x,
        "feed": {
            "dry_composition_wt_pct": {k: 100 * v for k, v in f.dry.items()},
            "moisture_ar": f.moisture,
            "LHV_dry_MJ_kg": f.lhv_dry(),
            "fossil_share_of_C": 1 - f.bio_C,
            "kg_raw_MSW_per_kg_dry_feed": r["msw_raw_per_kg_dry"],
            "kg_plastic_ar_per_kg_dry_feed": r["plastic_ar_per_kg_dry"],
        },
        "carbon_mol_per_kg_dry": {
            "feed": c["feed"],
            "fuels fossil": c["fossil"]["fuels"],
            "fuels biogenic": c["biogenic"]["fuels"],
            "AGR fossil": c["fossil"]["agr"],
            "AGR biogenic": c["biogenic"]["agr"],
            "flue fossil": c["fossil"]["flue"],
            "flue biogenic": c["biogenic"]["flue"],
            "closure": c["closure"],
        },
        "products_MJ_per_kg_dry": {"jet": jet, "all liquids": liq, "net power": e["net_power"]},
        "jet_share_of_liquid_energy": jet / liq,
        "jet_share_of_fuel_carbon": r["fuels_C_share_jet"],
        "landfill_counterfactual_kg_CO2e_per_kg_dry": g_lf,
        "landfill_counterfactual_total": gamma,
        "landfill_counterfactual_total_model": gamma_model,
        "CI_items_g_per_MJ_jet": br,
        "CI_sum_of_items": float(sum(br.values())),
        "CI_model": ci["CI"],
    }


c = uq.Case(ARCH, MIX, CCS, p, lp)
o = uq.limit_exact(c, METHOD, thr, p["feed_Cl_max_dry"], XS)
xs = o["x_star"]
pts = [0.0, 0.15, xs, 0.20]
res = [step(x) for x in pts]
say(out["case"])
say("")
say("1. Feed (per kg dry plant feed)")
for s in res:
    fd = s["feed"]
    say(
        f"  x = {100*s['x']:5.2f} %: C {fd['dry_composition_wt_pct']['C']:.2f}  H {fd['dry_composition_wt_pct']['H']:.2f}  "
        f"O {fd['dry_composition_wt_pct']['O']:.2f}  Cl {fd['dry_composition_wt_pct']['Cl']:.3f}  ash {fd['dry_composition_wt_pct']['ash']:.2f} wt% dry; "
        f"moisture {100*fd['moisture_ar']:.1f} %; LHV {fd['LHV_dry_MJ_kg']:.2f} MJ/kg dry; fossil share of C {fd['fossil_share_of_C']:.3f}; "
        f"raw MSW {fd['kg_raw_MSW_per_kg_dry_feed']:.3f} kg; plastic {fd['kg_plastic_ar_per_kg_dry_feed']:.3f} kg"
    )
say("")
say("2. Carbon (mol C per kg dry feed) and products")
for s in res:
    cm, pr = s["carbon_mol_per_kg_dry"], s["products_MJ_per_kg_dry"]
    say(
        f"  x = {100*s['x']:5.2f} %: feed {cm['feed']:.2f} = fuels {cm['fuels fossil']:.2f}f+{cm['fuels biogenic']:.2f}b, "
        f"AGR {cm['AGR fossil']:.2f}f+{cm['AGR biogenic']:.2f}b, flue {cm['flue fossil']:.2f}f+{cm['flue biogenic']:.2f}b "
        f"(closure {cm['closure']:.1e}); jet {pr['jet']:.3f} MJ, liquids {pr['all liquids']:.3f} MJ, net power {pr['net power']:.3f} MJ"
    )
say("")
say("3. Landfill counterfactual, eq. (10)-(11) (kg CO2e per kg dry feed; enters eq. (9) with a minus sign)")
for s in res:
    g = s["landfill_counterfactual_kg_CO2e_per_kg_dry"]
    say(f"  x = {100*s['x']:5.2f} %: " + "; ".join(f"{k} {v:+.4f}" for k, v in g.items()) + f"; total {s['landfill_counterfactual_total']:+.4f} (model {s['landfill_counterfactual_total_model']:+.4f})")
say("")
say("4. Jet carbon intensity, eq. (8)-(9) (g CO2e per MJ jet)")
for s in res:
    b = s["CI_items_g_per_MJ_jet"]
    say(f"  x = {100*s['x']:5.2f} %: " + "; ".join(f"{k} {v:+.2f}" for k, v in b.items() if abs(v) > 1e-9) + f"; sum {s['CI_sum_of_items']:.2f} (model {s['CI_model']:.2f})")
say("")
say(
    f"5. Blending limit, eq. (20): CI(0) = {res[0]['CI_model']:.2f} <= {thr:.1f}; CI rises with x and crosses {thr:.1f} at "
    f"x* = {100*xs:.2f} % (root-finding to 0.005 pp); the chlorine cap lies at {100*o['x_cl']:.2f} %, above x*, so carbon sets the limit."
)
for s in res:
    assert abs(s["CI_sum_of_items"] - s["CI_model"]) < 1e-9
    assert abs(s["landfill_counterfactual_total"] - s["landfill_counterfactual_total_model"]) < 1e-12
    assert abs(s["carbon_mol_per_kg_dry"]["closure"]) < 1e-9
assert abs(res[2]["CI_model"] - thr) < 1e-3
out.update({"x_star": xs, "x_cl": o["x_cl"], "threshold": thr, "points": res})
(ROOT / "results").mkdir(exist_ok=True)
with open(ROOT / "results" / "worked_example.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, default=float)
with open(ROOT / "results" / "worked_example.txt", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines) + "\n")
