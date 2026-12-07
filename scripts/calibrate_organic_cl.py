import csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wsaf import feedstock as fs, plant

BASE = "us_combusted_2018"
comp = fs.archetype(BASE)
tot = sum(comp.values())
pl = fs.plastic_mix("us_residual_2018")
dry = {
    k: w / tot * (1 - (pl.moisture if k == "plastic" else fs.component_feed(k).moisture))
    for k, w in comp.items()
    if w > 0
}
dry_tot = sum(dry.values())
cl_plastic = dry["plastic"] * pl.dry["Cl"]
dry_org = sum(v for k, v in dry.items() if k in fs.ORGANIC_CL)
rows = []
for share in (0.30, 0.48, 0.60):
    c = share / (1 - share) * cl_plastic / dry_org
    rows.append(
        {
            "case": f"non-plastic share of MSW chlorine {share:.2f}",
            "organic_Cl_wt_pct_dry": 100 * c,
            "US_combusted_MSW_Cl_wt_pct_dry": 100 * (cl_plastic + c * dry_org) / dry_tot,
            "chlorine_cap_plastic_pct": "",
        }
    )
    print(
        f"non-plastic share {share:.2f}: organic Cl {100 * c:.2f} wt% dry; US combusted MSW "
        f"{100 * (cl_plastic + c * dry_org) / dry_tot:.2f} wt% Cl dry"
    )

# Brooklyn: total chlorine 0.89 mass % of dry waste, plastics 0.46 (NBSIR 85-3213 abstract) -> 0.43 from other components
c_abs = 0.0043 * dry_tot / dry_org
fs.set_overrides({"msw.organic_Cl": round(100 * c_abs, 3)})
p = plant.load_process_params()


def feed_cl(x):
    return plant.run_case("us_residual_2018", "us_residual_2018", x, True, p)["feed"].dry["Cl"]


lo, hi = 0.0, 0.6
for _ in range(30):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if feed_cl(m) <= 0.01 else (lo, m)
rows.append(
    {
        "case": "absolute transfer (0.43 mass % non-plastic chlorine)",
        "organic_Cl_wt_pct_dry": 100 * c_abs,
        "US_combusted_MSW_Cl_wt_pct_dry": "",
        "chlorine_cap_plastic_pct": 100 * lo,
    }
)
fs.set_overrides({})
print(f"absolute transfer: organic Cl {100 * c_abs:.2f} wt% dry; chlorine cap {100 * lo:.1f}% plastic")

(ROOT / "results").mkdir(exist_ok=True)
with open(ROOT / "results" / "chlorine_calibration.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
