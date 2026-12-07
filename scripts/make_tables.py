import csv, re, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
OUT = R / "tables.md"
sys.path.insert(0, str(ROOT / "src"))
from wsaf import envelope as ev, lca, uncertainty as uq
from common import require

require("envelope.csv", "mc_xstar.csv", "mc_curves.npz")
lp = lca.load_lca_params()
E, M = pd.read_csv(R / "envelope.csv"), pd.read_csv(R / "mc_xstar.csv")
N_MC = np.load(R / "mc_curves.npz")["params"].shape[0]
MIX = "us_residual_2018"
TARGETS = ["CORSIA 10%", "50%", "EU 65%", "EU 70%"]
ROWS = [
    ("Physical, no counterfactual", "CI_none", "CI_none", TARGETS),
    ("Physical, landfill", "CI_landfill", "CI_landfill", TARGETS),
    ("Physical, incineration", "CI_incineration", "CI_incineration", TARGETS),
    ("Physical, US fate mix", "CI_us_mix", "CI_us_mix", TARGETS),
    ("CORSIA default value with LEC", "corsia_default_landfill", "corsia_default_lec", TARGETS[:1]),
    ("CORSIA actual value with LEC (central reading)", "corsia_actual_landfill", "corsia_actual_lec", TARGETS[:1]),
    (
        "CORSIA actual value with LEC, stored biogenic CO₂ credited",
        "corsia_actual_biocredit_landfill",
        "corsia_actual_lec_biocredit",
        TARGETS[:1],
    ),
]
BASES = [("EPA composition", "us_residual_2018"), ("¹⁴C-anchored composition", "us_residual_2018_14C")]


def p(v):
    return f"{100 * v:.1f}"


def m1(v):
    return f"{v:.1f}".replace("-", "−")


def cell(arch, m_env, m_mc, t):
    e = E[(E.archetype == arch) & (E.plastic == MIX) & (E.ccs) & (E.method == m_env) & (E.target == t)].iloc[0]
    m = M[(M.archetype == arch) & (M.ccs) & (M.method == m_mc) & (M.target == t)].iloc[0]
    if e.status == "none":
        c = "0"
    elif e.status == "min":
        c = f"{p(e.x_min)}–{p(e.x_star)}^w^"
    else:
        c = p(e.x_star) + ("^Cl^" if e.status == "chlorine" else "")
    if m.p95 > 0:
        c += f" ({p(m.p5)}–{p(m.p95)})"
    return c, float(e.CI_at_0)


def table3_limits():
    thr = {t: ev.threshold(t, lp) for t in TARGETS}
    head = ["Accounting and counterfactual", "CI at 0% plastic (g CO₂e MJ⁻¹)"] + [
        f"{ev.REDUCTION_LABEL[t].replace(' %', '%')} (≤\u00a0{thr[t]:.1f})" for t in TARGETS
    ]
    lines = [
        "| " + " | ".join(head) + " |",
        "|:" + "-" * 24 + "|" + "-" * 10 + ":|" + "|".join(["-" * 16 + ":"] * 4) + "|",
    ]
    for bname, arch in BASES:
        lines.append(f"| ***{bname}*** | | | | | |")
        for label, me, mm, ts in ROWS:
            cells, ci0 = [], None
            for t in TARGETS:
                if t in ts:
                    c, ci0 = cell(arch, me, mm, t)
                    cells.append(c)
                else:
                    cells.append("–")
            lines.append(f"| {label} | {m1(ci0)} | " + " | ".join(cells) + " |")
    nc = E[(E.plastic == MIX) & (~E.ccs) & (E.archetype.isin([a for _, a in BASES])) & (E.method.str.startswith("CI_"))]
    pos = nc[nc.x_star > 0]
    inc = pos[pos.method == "CI_incineration"]
    other = pos[pos.method != "CI_incineration"]
    if not (
        set(inc.target) == {"CORSIA 10%", "50%", "EU 65%"}
        and (inc.status == "chlorine").all()
        and set(other.archetype) <= {"us_residual_2018_14C"}
        and set(other.target) <= {"CORSIA 10%"}
    ):
        raise RuntimeError("the Table 3 note on limits without capture no longer matches results/envelope.csv")
    xcl = {a: float(inc[inc.archetype == a].x_star.iloc[0]) for _, a in BASES}
    oth = {m: float(other[other.method == m].x_star.iloc[0]) for m in other.method}
    ci0 = {
        (a, m): float(nc[(nc.archetype == a) & (nc.method == m)].CI_at_0.iloc[0])
        for _, a in BASES
        for m in ("CI_none", "CI_landfill", "CI_incineration", "CI_us_mix")
    }
    title = (
        "**Table 3 | Blending limits for US residual MSW with added plastic (US resin mix), with capture of the "
        "AGR CO₂.**"
    )
    note = (
        "Limits are the plastic share of the as-received plant feed (%) up to which the fuel meets each target at "
        f"every smaller share (equation (20)); central case, with Monte Carlo 5th–95th percentiles ({N_MC:,} draws) in "
        "parentheses where the 95th percentile is above zero. Column headings give the target as a reduction "
        "below the fossil comparator and the threshold in g CO₂e MJ⁻¹. Physical rows apply each target to the "
        "physical carbon intensity (equations (8)–(12)); CORSIA rows are carbon-intensity tests under CORSIA's methods (equations (13) and (14)), not certification, "
        "with the landfill emissions credit (LEC). ^Cl^ The 1 wt% chlorine cap binds; the limit set by carbon "
        "intensity lies higher. 0, MSW alone misses the target and no larger share meets it. Without capture, "
        "MSW alone has a carbon intensity of "
        f"{ci0[('us_residual_2018', 'CI_none')]:.1f}, {ci0[('us_residual_2018', 'CI_landfill')]:.1f}, "
        f"{ci0[('us_residual_2018', 'CI_incineration')]:.1f} and {ci0[('us_residual_2018', 'CI_us_mix')]:.1f} "
        "g CO₂e MJ⁻¹ with no counterfactual, landfill, incineration and the US fate mix on the EPA composition "
        f"({ci0[('us_residual_2018_14C', 'CI_none')]:.1f}, {ci0[('us_residual_2018_14C', 'CI_landfill')]:.1f}, "
        f"{ci0[('us_residual_2018_14C', 'CI_incineration')]:.1f} and {ci0[('us_residual_2018_14C', 'CI_us_mix')]:.1f} "
        "on the ¹⁴C-anchored composition). The limits for incineration then reach the chlorine cap "
        f"({p(xcl['us_residual_2018'])}% and {p(xcl['us_residual_2018_14C'])}%) for every target except 70% below 94, "
        "and on the ¹⁴C-anchored composition the 10% threshold admits "
        f"{p(oth.get('CI_landfill', 0))}% plastic with landfill and {p(oth.get('CI_us_mix', 0))}% with the US fate mix; "
        "all other physical and CORSIA actual-value limits without capture are zero (the CORSIA default value does "
        "not depend on capture)."
    )
    return "\n".join([title, "", *lines, "", note])


def load(f):
    with open(ROOT / "data" / "parameters" / f"{f}.csv", newline="", encoding="utf-8") as fh:
        return {r["name"]: r for r in csv.DictReader(fh)}


P = {"process": load("process"), "lca": load("lca"), "tea": load("tea"), "feed": load("feed")}
pct = lambda v: f"{100 * v:g}"
degC = lambda v: f"{v - 273.15:.0f}"
same = lambda v: f"{v:,.0f}" if v >= 1000 else f"{v:g}"
neg = lambda v: f"{-v:g}"
gap = lambda v: f"{v:g}".replace("-", "−")
TABLE1_ROWS = [
    ("Plant and gasifier", "tea", "plant_dry_tpd", "Plant capacity", "dry t d⁻¹", same, "[@swanson2010tp]"),
    ("", "tea", "online_frac", "Availability", "%", pct, "[@davis2018]"),
    ("", "process", "mrf_recovery_metal", "Metal recovery in the materials recovery facility", "%", pct, "assumption"),
    ("", "process", "mrf_recovery_glass", "Glass recovery in the materials recovery facility", "%", pct, "assumption"),
    ("", "process", "moisture_after_dryer", "Moisture after the dryer", "wt%", pct, "[@swanson2010tp]"),
    ("", "process", "T_gasifier_out", "Gasifier and reformer outlet temperature", "°C", degC, "assumption"),
    ("", "process", "wgs_approach", "Approach to shift equilibrium, ΔT", "K", gap, "assumption"),
    ("", "process", "steam_to_dry_feed", "Steam to dry feed, *m*~s~", "kg kg⁻¹", same, "[@swanson2010tp]"),
    ("", "process", "min_steam_to_C", "Minimum (steam + moisture) to carbon, *r*~SC~", "mol mol⁻¹", same, "assumption"),
    ("", "process", "O2_purity", "Oxygen purity", "mol%", pct, "[@swanson2010tp]"),
    ("", "process", "heat_loss_frac", "Heat loss, *f*~loss~", "% of feed LHV", pct, "assumption"),
    ("", "process", "char_C_frac_bio", "Unconverted biogenic carbon, *f*~char,b~", "%", pct, "assumption"),
    ("", "process", "char_C_frac_fossil", "Unconverted fossil carbon, *f*~char,f~", "%", pct, "assumption"),
    ("", "process", "ch4_C_frac", "Methane after reformer, *f*~CH₄~", "% of gas C", pct, "assumption"),
    ("", "process", "tar_C_frac", "Tar after reformer, *f*~tar~", "% of gas C", pct, "assumption"),
    (
        "Gas cleaning, synthesis and upgrading",
        "process",
        "P_FT",
        "Synthesis pressure",
        "bar",
        same,
        "[@swanson2010tp; @zhang2025]",
    ),
    ("", "process", "H2_CO_target", "H₂/CO after shift, *r*", "mol mol⁻¹", same, "[@swanson2010tp; @zhang2025]"),
    ("", "process", "agr_CO2_removal", "CO₂ removal in AGR", "%", pct, "assumption"),
    ("", "process", "ft_alpha", "Chain-growth probability, *α*", "–", same, "[@swanson2010tp]"),
    ("", "process", "ft_CH4_sel", "Methane selectivity, *s*~CH₄~", "% of C", pct, "assumption"),
    (
        "",
        "process",
        "ft_CO_conv",
        "Overall CO conversion with recycle, *X*~CO~",
        "%",
        pct,
        "[@swanson2010tp; @zhang2025]",
    ),
    ("", "process", "ref_jet", "Refinery product: jet", "% of FT product", pct, "[@deklerk2011]"),
    ("", "process", "ref_gasoline", "Refinery product: naphtha", "% of FT product", pct, "[@deklerk2011]"),
    ("", "process", "ref_diesel", "Refinery product: diesel", "% of FT product", pct, "[@deklerk2011]"),
    ("", "process", "ref_lpg_fuelgas", "Refinery product: LPG and fuel gas", "% of FT product", pct, "[@deklerk2011]"),
    ("", "process", "boiler_eff", "Boiler efficiency (LHV)", "%", pct, "assumption"),
    ("", "process", "eta_HP", "Steam-cycle efficiency, high-pressure steam", "%", pct, "assumption"),
    ("", "process", "feed_Cl_max_dry", "Chlorine cap on dry feed", "wt%", pct, "[@iso21640]"),
    ("", "feed", "msw.organic_Cl", "Chlorine of non-plastic MSW components", "wt% dry", same, "[@nbs1985]"),
    ("Life cycle", "lca", "grid_EF", "Grid emission factor, *EF*~grid~", "kg CO₂e kWh⁻¹", same, "[@greet2025]"),
    ("", "lca", "msw_collection", "MSW collection, *e*~coll,M~", "kg CO₂e t⁻¹", same, "assumption"),
    (
        "",
        "lca",
        "mpw_collection_sorting",
        "Plastic collection and sorting, *e*~coll,P~",
        "kg CO₂e t⁻¹",
        same,
        "assumption",
    ),
    ("", "lca", "ccs_transport_storage", "CO₂ transport and storage, *e*~TS~", "kg CO₂e t⁻¹ CO₂", same, "[@greet2025]"),
    ("", "lca", "fuel_td", "Fuel transport and distribution, *e*~TD~", "g CO₂e MJ⁻¹", same, "assumption"),
    ("", "lca", "wte_net_elec_eff", "Incinerator net electrical efficiency, *η*~WtE~", "% of LHV", pct, "derived"),
    ("", "lca", "gwp_ch4_bio", "Methane global warming potential, *GWP*", "kg CO₂e kg⁻¹", same, "[@icao_doc07]"),
    ("", "lca", "lf_F", "Methane fraction of landfill gas, *F*", "–", same, "[@icao_doc07]"),
    ("", "lca", "lf_OX", "Oxidation in landfill cover, *OX*", "–", same, "[@icao_doc07]"),
    (
        "",
        "lca",
        "lf_capture_energy_eff",
        "Landfill-gas power, *η*~LFG~ (efficiency × capacity factor)",
        "–",
        same,
        "[@icao_doc07]",
    ),
    ("", "lca", "lf_docf_scale", "Scale on decay fractions, *s*~f~", "–", same, "assumption"),
    ("", "lca", "lf_capture", "Scale on gas-collection efficiencies, *s*~c~", "–", same, "assumption"),
    ("Economics", "tea", "scale_exp", "Capital scaling exponent", "–", same, "[@swanson2010tp]"),
    ("", "tea", "contingency", "Contingency", "%", pct, "[@swanson2010tp]"),
    ("", "tea", "irr", "Internal rate of return, *i*", "%", pct, "[@davis2018]"),
    ("", "tea", "life_yr", "Plant life", "yr", same, "[@davis2018]"),
    ("", "tea", "equity_frac", "Equity share", "%", pct, "[@davis2018]"),
    ("", "tea", "loan_rate", "Loan interest (10-year term)", "%", pct, "[@davis2018]"),
    ("", "tea", "tax_rate", "Income tax, *τ*", "%", pct, "[@davis2018]"),
    ("", "tea", "tipping_fee", "Tipping fee received", "USD t⁻¹ raw MSW", neg, "[@eref2023]"),
    ("", "tea", "plastic_price", "Price paid for plastic", "USD t⁻¹", gap, "assumption"),
    ("", "tea", "metal_credit", "Recovered metal", "USD t⁻¹", same, "assumption"),
    ("", "tea", "elec_price_export", "Exported electricity", "USD kWh⁻¹", same, "assumption"),
    ("", "tea", "ccs_ts_cost", "CO₂ transport and storage", "USD t⁻¹ CO₂", same, "[@netl_qgess2024]"),
    ("", "tea", "fossil_jet_price", "Fossil jet price, *P*~fossil~", "USD GJ⁻¹", same, "[@eia_spot]"),
]


def table1_design():
    lines = [
        "| Input | Unit | Central value (range sampled) | Source |",
        "|:" + "-" * 40 + "|:" + "-" * 14 + "|" + "-" * 18 + ":|:" + "-" * 12 + "|",
    ]
    for sec, f, name, label, unit, tr, src in TABLE1_ROWS:
        r = P[f][name]
        v = tr(float(r["value"]))
        try:
            lo, hi = float(r["low"]), float(r["high"])
            if hi > lo:
                a, b = sorted((tr(lo), tr(hi)), key=lambda s: float(s.replace("−", "-")))
                v += f" ({a} to {b})" if ("−" in a or "−" in b) else f" ({a}–{b})"
        except (KeyError, ValueError, TypeError):
            pass
        if sec:
            lines.append(f"| ***{sec}*** | | | |")
        lines.append(f"| {label} | {unit} | {v} | {src} |")
    title = "**Table 1 | Design basis and principal inputs.**"
    ref = {
        k: float(P["process"][k]["value"])
        for k in ("ref_jet", "ref_gasoline", "ref_diesel", "ref_lpg_fuelgas", "ref_unrecovered")
    }
    unrec, ref_sum = 100 * ref["ref_unrecovered"], 100 * sum(ref.values())
    note = (
        "Ranges are sampled from triangular distributions with the central value as mode (Methods); inputs without "
        f"a range are fixed. All {len(uq.ranged())} sampled inputs are listed in Supplementary Table 7, and every input with its "
        "source, derivation or basis in Supplementary Table 8. Refinery products are mass shares of the total "
        f"low-temperature FT product ({unrec:.1f}% is not recovered; de Klerk’s shares sum to {ref_sum:.1f}% and are normalised). "
        "Assumption, an engineering assumption; derived, a value derived from published data; both "
        "are documented with the sources that inform them in Supplementary Table 8. Symbols are those of "
        "equations (1)–(22)."
    )
    return "\n".join([title, "", *lines, "", note])


SOURCES = {
    "swanson2010tp": "Swanson et al. 2010",
    "davis2018": "Davis et al. 2018",
    "zhang2025": "Zhang et al. 2025",
    "deklerk2011": "de Klerk 2011",
    "iso21640": "ISO 21640:2021",
    "nbs1985": "NBS 1985",
    "greet2025": "GREET 2025",
    "icao_doc07": "ICAO CORSIA methodology 2025",
    "eref2023": "EREF 2023",
    "netl_qgess2024": "NETL 2024",
    "eia_spot": "US EIA spot prices",
}


def plain(md):
    md = re.sub(
        r"\[@([^\]]+)\]", lambda m: "; ".join(SOURCES[k.strip().lstrip("@")] for k in m.group(1).split(";")), md
    )
    md = re.sub(r"~([^~\s|]+)~", r"<sub>\1</sub>", md)
    return re.sub(r"\^([^\^\s|]+)\^", r"<sup>\1</sup>", md)


if __name__ == "__main__":
    OUT.write_text(plain(table1_design() + "\n\n\n" + table3_limits()) + "\n", encoding="utf-8", newline="\n")
    print("Tables 1 and 3 written to results/tables.md")
