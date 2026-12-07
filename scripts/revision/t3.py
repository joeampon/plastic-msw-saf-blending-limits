import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import numpy as np
from wsaf import plant, lca, uncertainty as uq, envelope as ev, feedstock as fs

US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
XS = np.round(np.arange(0, 0.901, 0.025), 3)
ROWS = [(f"CI_{cf}", t) for cf in ("none", "landfill", "incineration", "us_mix") for t in ev.TARGETS] + [
    ("corsia_default_lec", "CORSIA 10%"),
    ("corsia_actual_lec", "CORSIA 10%"),
    ("corsia_actual_lec_biocredit", "CORSIA 10%"),
]


def table3(p=None, lp=None, archs=(US, US14), ccs=True, plastic=MIX, feed_ov=None, rows=ROWS):
    fs.set_overrides(feed_ov or {})
    p = p or plant.load_process_params()
    lp = lp or lca.load_lca_params()
    out = {}
    for a in archs:
        c = uq.Case(a, plastic, ccs, p, lp)
        cl = np.array([c.cl(x) for x in XS])
        for m, t in rows:
            ci = np.array([c.value(x, m) for x in XS])
            o = uq.limit_exact(c, m, ev.threshold(t, lp), p["feed_Cl_max_dry"], XS, ci, cl)
            o["CI0"] = ci[0]
            out[(a, m, t)] = o
    fs.set_overrides({})
    return out


def fmt(o):
    s = f"{100*o['x_star']:.1f}"
    if o["status"] == "chlorine":
        s += f"Cl[C {'>90' if o['status_carbon']=='all' else f'{100*o['x_carbon']:.1f}'}]"
    if o["status"] == "window":
        s += f"w[{100*o['x_min']:.1f}-{100*o['x_max']:.1f}]"
    return s
