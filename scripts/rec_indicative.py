import csv, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wsaf import plant, policy, lca, envelope as ev
from common import require

require("numbers.json")
p, lp = plant.load_process_params(), lca.load_lca_params()
N = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
_lines = (
    (ROOT / "data" / "raw" / "policy" / "corsia_doc07_recycling_factors.csv").read_text(encoding="utf-8").splitlines()
)
F = {r[1]: r for r in csv.reader(l for l in _lines if not l.startswith("#"))}
L = 0.75
CRED = {
    "steel": L * float(F["Steel"][5]) / 1e6 - float(F["Steel"][4]) * lp["grid_EF"],
    "aluminium": L * float(F["Aluminium"][5]) / 1e6 - float(F["Aluminium"][4]) * lp["grid_EF"],
}
THR = ev.threshold("CORSIA 10%", lp)


def rec_g_mj(r, al):
    m = r["recovered"].get("metal", 0.0)
    _, _, prod = policy._products(r)
    return m * ((1 - al) * CRED["steel"] + al * CRED["aluminium"]) / prod * 1000


rows = []
for arch in ("us_residual_2018", "us_residual_2018_14C"):
    xcl = N["x_cl_limit_mix"][arch]
    xs = np.arange(0, xcl + 1e-9, 0.0025)
    runs = [plant.run_case(arch, "us_residual_2018", float(x), True, p) for x in xs]
    for al in (0.0, 0.2):
        out = {"archetype": arch, "aluminium_share": al}
        for method in ("default", "actual"):
            vals = []
            for r in runs:
                c = policy.corsia(r, lp, "landfill", method)
                vals.append(max(0.0, c["core"] - c["LEC"] - rec_g_mj(r, al)))
            ok = np.array(vals) <= THR
            lim = 0.0 if not ok[0] else float(xs[np.argmin(ok)] if not ok.all() else xcl)
            if ok[0] and not ok.all():
                k = int(np.argmin(ok))
                lim = float(xs[k - 1])
            out[f"{method}_x0"] = vals[0]
            out[f"{method}_limit"] = lim
            out[f"{method}_limit_status"] = "chlorine" if ok.all() else ("none" if not ok[0] else "cross")
        out["REC_x0_g_MJ"] = rec_g_mj(runs[0], al)
        rows.append(out)
with open(ROOT / "results" / "rec_indicative.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(
        f"{r['archetype']:22s} aluminium {r['aluminium_share']:.0%}: limit {100 * r['default_limit']:.1f}% (default value), "
        f"{100 * r['actual_limit']:.1f}% (actual value); credit at no plastic {r['REC_x0_g_MJ']:.1f} g CO2e/MJ"
    )
print("written to results/rec_indicative.csv")
