import sys, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np, pandas as pd
from wsaf import plant, lca, policy, gasifier as gz, thermo as th, feedstock as fs

p0, lp = plant.load_process_params(), lca.load_lca_params()
rows, detail = [], {}


def add(test, quantity, model, reference, unit, ref_source, note=""):
    rows.append(
        {
            "test": test,
            "quantity": quantity,
            "model": model,
            "reference": reference,
            "unit": unit,
            "abs_diff": (model - reference)
            if isinstance(reference, (int, float)) and not math.isnan(reference)
            else np.nan,
            "source": ref_source,
            "note": note,
        }
    )


worst = 0.0
for a in ("us_residual_2018", "us_residual_2018_14C", "waw3_LMIC", "waw3_HIC"):
    for pl in ("PE", "PP", "PS", "PET", "PVC", "us_residual_2018", "BluC_MPW"):
        for x in (0.0, 0.25, 0.5, 0.9):
            for ccs in (False, True):
                r = plant.run_case(a, pl, x, ccs, p0)
                worst = max(worst, abs(r["carbon"]["closure"]) / r["carbon"]["feed"])
add("V1 closure", "max relative carbon closure error over a 224-case sweep of compositions, polymers, plastic shares and capture (closure is also asserted in every model run)", worst, 0.0, "-", "mass balance", "target < 1e-4")

add(
    "V2 thermo",
    "K_WGS at 1000 K",
    th.k_eq(th.WGS, 1000.0),
    1.438,
    "-",
    "NIST-JANAF 1000 K: dfG CO -200.275, H2O -192.590, CO2 -395.886 kJ/mol -> dG -3.021 kJ/mol",
    "",
)

_st = dict(C=47.28, H=5.06, O=40.63, N=0.80, S=0.22, Cl=0.0, ash=6.00)
stover = fs.Feed("stover", {k: v / sum(_st.values()) for k, v in _st.items()}, 0.10, 1.0)
p = dict(
    p0,
    T_gasifier_out=1573.15,
    ch4_C_frac=0.0,
    tar_C_frac=0.0,
    char_C_frac_bio=0.0,
    steam_to_dry_feed=0.48,
    moisture_after_dryer=0.10,
)
g = gz.run(stover, p, O2_fixed=0.35 * 1000 / 31.998).gas
tot = sum(g.values())
ref = {"H2": 0.310, "CO": 0.264, "CO2": 0.137, "H2O": 0.280}
for k, v in ref.items():
    add(
        "V3 Swanson HT (1300 C, O2 0.35, steam 0.48 kg/kg)",
        f"{k} wet mol frac",
        g[k] / tot,
        v,
        "mol/mol",
        "Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6",
        "equilibrium check; same O2 and steam as reference",
    )

ar = dict(C=41.76, H=5.05, O=23.39, N=3.02, S=0.13, Cl=0.25, ash=11.80)
s = sum(ar.values())
rdf = fs.Feed("Swindon_RDF", {k: v / s for k, v in ar.items()}, 0.146, 0.6)
o2_dry = 0.28 / (1 - 0.146) * 1000 / 31.998
steam_kg = 2.7 * o2_dry * 18.015 / 1000
pv = dict(
    p0,
    T_gasifier_out=1053.15,
    ch4_C_frac=9.0 / (8.2 + 21.1 + 9.0),
    tar_C_frac=0.10,
    char_C_frac_bio=0.05,
    char_C_frac_fossil=0.05,
    steam_to_dry_feed=steam_kg,
    moisture_after_dryer=0.146,
    O2_purity=0.95,
)
gv = gz.run(rdf, pv, O2_fixed=o2_dry).gas
add(
    "V4 Swindon pilot (fixed O2, steam)",
    "H2/CO",
    gv["H2"] / gv["CO"],
    20.8 / 8.2,
    "mol/mol",
    "Sebastiani et al. 2021 Fuel Process. Technol. 216:106783 Fig. 5 (digitised)",
    "raw BFB, no reformer; tests WGS-equilibrium assumption",
)
add("V4 Swindon pilot (fixed O2, steam)", "CO2/CO", gv["CO2"] / gv["CO"], 21.1 / 8.2, "mol/mol", "same", "")
wet = gv["H2"] + gv["CO"] + gv["CO2"] + gv["H2O"] + gv["CH4"]
add(
    "V4 Swindon pilot (fixed O2, steam)",
    "H2O share of H2+CO+CO2+CH4+H2O",
    gv["H2O"] / wet,
    30.6 / (20.8 + 8.2 + 21.1 + 9.0 + 30.6),
    "mol/mol",
    "same",
    "",
)
pe = dict(pv)
g_eb = gz.run(rdf, pe)
add(
    "V4 Swindon pilot (energy balance)",
    "O2 demand, kg per kg as received",
    g_eb.O2 * 31.998 / 1000 * (1 - 0.146),
    0.28,
    "kg/kg",
    "Sebastiani 2021 Table 4 / Sec. 3.1 (0.28)",
    "adiabatic + 2% heat loss at 780 C, same steam",
)

r = plant.run_case("us_residual_2018", "us_residual_2018", 0.0, False, p0)
gg = r["syngas"]
dry = {k: gg[k] for k in ("H2", "CO", "CO2", "CH4")}
t = sum(dry.values())
for k, ref in (("H2", 34.47), ("CO", 37.11), ("CO2", 22.55), ("CH4", 2.59)):
    add(
        "V5 commercial MSW O2/steam gasifier (900 C)",
        f"{k} dry vol% (of H2+CO+CO2+CH4)",
        100 * dry[k] / t,
        100 * ref / (34.47 + 37.11 + 22.55 + 2.59),
        "%",
        "Zhang et al. 2025 Nat. Sustain. SI (RunTsing)",
        "different feed (US residual MSW vs Chinese RDF); plausibility only",
    )

for a, lab in (
    ("us_combusted_2018", "EPA material-flow composition"),
    ("us_combusted_2018_14C", "14C-anchored (calibrated)"),
):
    m = fs.msw(fs.archetype(a))
    add(
        "V6 fossil C share of US combusted MSW",
        lab,
        1 - m.bio_C,
        0.40,
        "frac",
        "US EPA GHGRP Subpart C, 79 WtE plants, 7105 samples (median biogenic 0.60, IQR 0.58-0.63)",
        "calibrated by construction" if "14C" in a else "independent",
    )

for a in ("us_residual_2018", "waw3_HIC", "waw3_LMIC"):
    msw, _, _ = plant.residual_msw(a, p0)
    vals = []
    for bio in (1.0, 0.0):
        f = fs.Feed("tagged", msw.dry, msw.moisture, bio)
        orig = plant.residual_msw
        plant.residual_msw = lambda arch, pp, f=f: (f, {"metal": 0.0, "glass": 0.0}, 1.0)
        try:
            rr = plant.run_case(a, "PE", 0.0, False, p0)
        finally:
            plant.residual_msw = orig
        vals.append(policy.corsia(rr, lp, "none", "actual")["core"])
    add(
        "V7 CORSIA (same plant, NBC 0 vs 1)",
        f"intercept, {a}",
        vals[0],
        5.2,
        "g/MJ",
        "ICAO Doc 06 Nov 2025 Table 1 row 1.3",
        "",
    )
    add(
        "V7 CORSIA (same plant, NBC 0 vs 1)",
        f"slope, {a}",
        vals[1] - vals[0],
        170.5,
        "g/MJ per unit NBC",
        "ICAO Doc 06 Nov 2025 Table 1 row 1.4",
        "slope = feed carbon per MJ of products; higher means a less carbon-efficient plant than ICAO's reference",
    )
    detail.setdefault("corsia_tagged", {})[a] = {"intercept": vals[0], "slope": vals[1] - vals[0]}
nbc, ci = [], []
for pl in ("PE", "PP", "PET", "us_residual_2018"):
    for x in np.linspace(0, 0.6, 7):
        rr = plant.run_case("us_residual_2018", pl, x, False, p0)
        o = policy.corsia(rr, lp, "none", "actual")
        nbc.append(o["NBC"])
        ci.append(o["core"])
detail["corsia_blends"] = {"nbc": nbc, "ci": ci}

df = pd.DataFrame(rows)
(ROOT / "results").mkdir(exist_ok=True)
df.to_csv(ROOT / "results" / "validation.csv", index=False, lineterminator="\n")
(ROOT / "results" / "validation_detail.json").write_text(
    json.dumps(detail, indent=1) + "\n", encoding="utf-8", newline="\n"
)
pd.set_option("display.width", 220)
print(df[["test", "quantity", "model", "reference", "abs_diff"]].round(4).to_string())
