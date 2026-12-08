"""Article tables built directly from the results files, so that the release reproduces them as printed."""
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1] / "results"

TABLE3_HEADER = [
    "Accounting and counterfactual",
    "CI at 0% plastic (g CO₂e MJ⁻¹)",
    "10% below 89 (≤ 80.1)",
    "50% below 89 (≤ 44.5)",
    "65% below 94 (≤ 32.9)",
    "70% below 94 (≤ 28.2)",
]
TARGETS = ["CORSIA 10%", "50%", "EU 65%", "EU 70%"]
ROWS = [
    ("CI_none", "CI_none", "Physical, no counterfactual"),
    ("CI_landfill", "CI_landfill", "Physical, landfill"),
    ("CI_incineration", "CI_incineration", "Physical, incineration"),
    ("CI_us_mix", "CI_us_mix", "Physical, US fate mix"),
    ("corsia_default_landfill", "corsia_default_lec", "CORSIA default value with LEC"),
    ("corsia_actual_landfill", "corsia_actual_lec", "CORSIA actual value with LEC (central reading)"),
    ("corsia_actual_biocredit_landfill", "corsia_actual_lec_biocredit", "CORSIA actual value with LEC, stored biogenic CO₂ credited"),
]
BASES = [("us_residual_2018", "EPA composition"), ("us_residual_2018_14C", "¹⁴C-anchored composition")]

TABLE3_NOTE = "Limits are the plastic share of the as-received plant feed (%) up to which the fuel meets each target at every smaller share (equation (20)), found by root-finding on the model; central case, with Monte Carlo 5th–95th percentiles (2,000 draws) in parentheses where the 95th percentile is above zero. Column headings give the target as a reduction below the fossil comparator and the threshold in g CO₂e MJ⁻¹. Physical rows apply each target to the physical carbon intensity (equations (8)–(12)); CORSIA rows are carbon-intensity tests under CORSIA's methods (equations (13) and (14)) with the landfill emissions credit (LEC), not certification (Table 4). ^{Cl} The 1 wt% chlorine cap binds; the limit set by carbon intensity alone is given in brackets. 0, MSW alone misses the target and no larger share meets it; –, not applicable (CORSIA sets only the 10% threshold). With capture, no Monte Carlo draw is a window case (MSW alone fails but a larger share passes; Supplementary Table 11). Without capture, MSW alone has a carbon intensity of 118.5, 104.6, 31.3 and 90.6 g CO₂e MJ⁻¹ with no counterfactual, landfill, incineration and the US fate mix on the EPA composition (93.9, 79.2, 31.3 and 70.0 on the ¹⁴C-anchored composition). The limits for incineration then reach the chlorine cap (27.2% and 30.1%) for every target except 70% below 94, and on the ¹⁴C-anchored composition the 10% threshold admits 0.4% plastic with landfill and 5.1% with the US fate mix; all other physical and CORSIA actual-value limits without capture are zero (the CORSIA default value itself does not depend on capture, and with the landfill credit it changes by less than 0.1 g CO₂e MJ⁻¹ for US waste). Under the gasifier calibrated to the commercial plant, every limit is given in Supplementary Table 13."


def minus(s):
    return s.replace("-", "−")


def table3_rows():
    """Rows of Table 3 as printed in the article; group-header rows are returned as one-cell lists."""
    E = pd.read_csv(R / "envelope.csv")
    M = pd.read_csv(R / "mc_xstar.csv")
    rows, groups = [list(TABLE3_HEADER)], []
    for a, lab in BASES:
        groups.append(len(rows))
        rows.append([lab])
        for m, mm, name in ROWS:
            row = [name]
            sel = (E.archetype == a) & (E.plastic == "us_residual_2018") & (E.ccs) & (E.method == m)
            row.append(minus(f"{E[sel].iloc[0].CI_at_0:.1f}"))
            for t in TARGETS:
                e = E[sel & (E.target == t)]
                if not len(e) or (m.startswith("corsia") and t != "CORSIA 10%"):
                    row.append("–")
                    continue
                e = e.iloc[0]
                mc = M[(M.archetype == a) & (M.ccs) & (M.method == mm) & (M.target == t)].iloc[0]
                s = "0" if e.status == "none" else f"{100 * e.x_star:.1f}"
                if e.status == "chlorine":
                    c = ">90" if e.status_carbon_only == "all" else f"{100 * e.x_star_carbon_only:.1f}"
                    s += f"^{{Cl}} [{c}]"
                if mc.p95 > 0:
                    s += f" ({100 * mc.p5:.1f}–{100 * mc.p95:.1f})"
                row.append(s)
            rows.append(row)
    return rows, groups


def table3_markdown():
    rows, groups = table3_rows()
    out = ["Table 3. Blending limits for US residual MSW with the US resin mix and capture (% of plant feed as received).", ""]
    out.append("| " + " | ".join(rows[0]) + " |")
    out.append("|" + "---|" * len(rows[0]))
    for i, r in enumerate(rows[1:], 1):
        if i in groups:
            out.append("| **" + r[0] + "** |" + " |" * (len(rows[0]) - 1))
        else:
            out.append("| " + " | ".join(c.replace("^{Cl}", "<sup>Cl</sup>") for c in r) + " |")
    out += ["", TABLE3_NOTE.replace("^{Cl}", "Cl:"), ""]
    return "\n".join(out)
