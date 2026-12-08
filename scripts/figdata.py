import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import matplotlib

matplotlib.use("Agg")
import numpy as np, pandas as pd
import figstyle as S
from common import require
from wsaf import plant, lca, tea, params, envelope as ev
from wsaf.policy import CORSIA_DEFAULT as _CD

CD_A, CD_B = _CD

S.setup()
RES, FIG = ROOT / "results", ROOT / "figures"
require(
    "grid.csv",
    "envelope.csv",
    "mc_xstar.csv",
    "sobol.csv",
    "mc_curves.npz",
    "scenarios.csv",
    "landfill_sensitivity.csv",
    "run_all.log",
    "validation.csv",
    "validation_detail.json",
    "process_streams.json",
)
FIG.mkdir(exist_ok=True)
G = pd.read_csv(RES / "grid.csv")
E = pd.read_csv(RES / "envelope.csv")
MCX = pd.read_csv(RES / "mc_xstar.csv")
SOB_ALL = pd.read_csv(RES / "sobol.csv")
SOB = SOB_ALL[~SOB_ALL.case.str.contains("CI@")].copy()
MC = np.load(RES / "mc_curves.npz", allow_pickle=False)
MC_CASES = list(MC["cases"])
lp = lca.load_lca_params()
p0 = plant.load_process_params()
TP = tea.load_tea_params()
THR = {t: ev.threshold(t, lp) for t in ev.TARGETS}
CLMAX = p0["feed_Cl_max_dry"]
US, US14, MIX = "us_residual_2018", "us_residual_2018_14C", "us_residual_2018"
CF4 = ["none", "landfill", "us_mix", "incineration"]
JET = TP["fossil_jet_price"]
_jr = next(r for r in params.load("tea") if r["name"] == "fossil_jet_price")
JET_LO, JET_HI = float(_jr["low"]), float(_jr["value"])
_sob = re.findall(r"Sobol N=(\d+)", (RES / "run_all.log").read_text(encoding="utf-8"))
if not _sob:
    raise SystemExit("results/run_all.log has no 'Sobol N=' line: run scripts/run_all.py to completion first")
SOB_N = int(_sob[-1])
SCN = pd.read_csv(RES / "scenarios.csv")
LFS = pd.read_csv(RES / "landfill_sensitivity.csv")


def num(v, d=0):
    return f"{v:.{d}f}".replace("-", "\u2212")


def sel(arch=US, plastic=MIX, ccs=False):
    return G[(G.archetype == arch) & (G.plastic == plastic) & (G.ccs == ccs)].sort_values("x")


def env(arch, method, target, ccs, plastic=MIX):
    return E[
        (E.archetype == arch) & (E.plastic == plastic) & (E.ccs == ccs) & (E.method == method) & (E.target == target)
    ].iloc[0]


def x_cl(arch=US, plastic=MIX):
    d = sel(arch, plastic)
    return float(np.interp(CLMAX, d.Cl_dry, d.x)) * 100 if d.Cl_dry.max() > CLMAX else None


def mc_band(arch, ccs, key, q=(5, 95)):
    i = MC_CASES.index(f"{arch}|{MIX}|{ccs}")
    a = MC[key][:, i, :]
    return MC["x"] * 100, np.percentile(a, q[0], axis=0), np.percentile(a, 50, axis=0), np.percentile(a, q[1], axis=0)


PNICE = {
    "msw.organic_Cl": "Chlorine of non-plastic MSW",
    "lf_capture": "Landfill-gas collection (scale)",
    "lf_docf_scale": "Landfill decay fraction (DOC$_f$)",
    "msw.plastic_factor": "Plastic share of MSW",
    "msw.food_factor": "Food share of MSW",
    "textiles.bio_C": "Biogenic share of textiles",
    "textiles_14C.bio_C": "Biogenic share of textiles",
    "rubber_leather.bio_C": "Biogenic share of rubber, leather",
    "plastic.ash": "Ash in plastic",
    "plastic.moisture_ar": "Moisture of plastic",
    "food.moisture_ar": "Moisture of food waste",
    "ref_jet": "Refinery jet yield",
    "ref_gasoline": "Refinery naphtha yield",
    "ref_diesel": "Refinery diesel yield",
    "min_steam_to_C": "Minimum steam/carbon",
    "hc_C_frac_raw_fossil": "Hydrocarbons in raw gas (fossil)",
    "lf_operation": "Landfill operation",
    "feed_Cl_max_dry": "Chlorine cap on feed",
    "grid_EF": "Grid carbon intensity",
    "ft_CO_conv": "FT CO conversion",
    "agr_CO2_removal": "CO$_2$ removal in AGR",
    "eta_HP": "Steam-cycle efficiency",
    "ft_CH4_sel": "FT methane selectivity",
    "ref_lpg_fuelgas": "Refinery gas yield",
    "ch4_C_frac": "CH$_4$ slip after reformer",
    "char_C_frac_bio": "Unconverted biogenic char",
    "asu_kwh_per_kg_O2": "ASU power",
    "agr_kwh_per_kg_CO2": "AGR power",
    "P_gasifier": "Gasifier pressure",
    "wte_net_elec_eff": "WtE electric efficiency",
    "mpw_collection_sorting": "Plastic collection & sorting",
    "char_C_frac_fossil": "Unconverted fossil char",
    "msw_collection": "MSW collection",
}
