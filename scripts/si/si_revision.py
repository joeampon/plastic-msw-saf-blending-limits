"""Supplementary Tables 11-24 and Supplementary Note 1, added in revision (SE-ART-10-2026-001335).
Every value is read from results/ and data/ files; build_si.py calls revision_parts()."""
import json
import pandas as pd

US, US14 = "us_residual_2018", "us_residual_2018_14C"
BASE = {US: "EPA", US14: "¹⁴C"}
TLAB = {"CORSIA 10%": "10% below 89", "50%": "50% below 89", "EU 65%": "65% below 94", "EU 70%": "70% below 94"}
TORDER = ["CORSIA 10%", "50%", "EU 65%", "EU 70%"]
MNAME = {
    "CI_none": "Physical, no counterfactual",
    "CI_landfill": "Physical, landfill",
    "CI_incineration": "Physical, incineration",
    "CI_us_mix": "Physical, US fate mix",
    "corsia_default_lec": "CORSIA default value with LEC",
    "corsia_actual_lec": "CORSIA actual value with LEC (central reading)",
    "corsia_actual_lec_biocredit": "CORSIA actual value with LEC, stored biogenic CO₂ credited",
    "corsia_default_landfill": "CORSIA default value with LEC",
    "corsia_actual_landfill": "CORSIA actual value with LEC (central reading)",
    "corsia_actual_biocredit_landfill": "CORSIA actual value with LEC, stored biogenic CO₂ credited",
    "corsia_default_none": "CORSIA default value, no LEC",
    "corsia_actual_none": "CORSIA actual value, no LEC",
    "corsia_actual_biocredit_none": "CORSIA actual value, no LEC, stored biogenic CO₂ credited",
}



def sym_md(t):
    """ASCII symbol notation (x_sub, x^sup) to pandoc markdown with true sub- and superscripts; single Latin letters in italics."""
    import re as _re

    def one(m):
        base, prime, sub, sup = m.group(1), m.group(2) or "", m.group(3), m.group(4)
        b = f"*{base}*" if (len(base) == 1 and base.isascii() and base.isalpha()) else base
        out = b + prime + (f"~{sub}~" if sub else "") + (f"^{sup}^" if sup else "")
        return out

    return _re.sub(r"(?<![\w~*])([A-Za-zΓφωημλβ]+|CH₄|CO₂|1)(′)?(?:_((?:[^\s,^/()]|,(?=\S))+))?(?:\^([^\s,/()]+))?(?![\w])",
                   lambda m: one(m) if (m.group(3) or m.group(4)) else m.group(0), t)

def f1(v):
    return "–" if v is None or pd.isna(v) else f"{v:.1f}".replace("-", "−")


def f2(v):
    from decimal import Decimal, ROUND_HALF_UP

    if v is None or pd.isna(v):
        return "–"
    return str(Decimal(repr(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)).replace("-", "−")


def lim(v, st=None, carbon=None):
    """Limit in % with the class mark used in Table 3: (Cl) cap binds, with the carbon-only limit in brackets."""
    if v is None or pd.isna(v):
        return "–"
    s = f"{100 * v:.1f}"
    if st == "chlorine":
        s += " (Cl)"
        if carbon is not None and not pd.isna(carbon):
            s += f" [{100 * carbon:.1f}{'' if carbon < 0.8999 else '+'}]".replace("[90.0+]", "[>90]")
    elif st == "none":
        s += " (–)"
    return s


def revision_parts(R, ROOT, ref, md_table):
    P = []
    add = P.extend

    # ---------------- Supplementary Table 11
    M = pd.read_csv(R / "mc_xstar.csv")
    rows = []
    for _, r in M.iterrows():
        rows.append({
            "Baseline": BASE[r.archetype], "Capture": "yes" if r.ccs else "no", "Accounting and counterfactual": MNAME.get(r.method, r.method),
            "Target": TLAB[r.target], "From zero": int(r.n_from_zero), "Window": int(r.n_window), "None": int(r.n_none),
            "Window bounds, median (%)": (f"{100 * r.window_xmin_p50:.1f}–{100 * r.window_xmax_p50:.1f}" if r.n_window > 0 else "–"),
            "Largest grid − exact difference (pp)": f"{100 * r.grid_max_abs_diff:.2f}",
        })
    E = pd.read_csv(R / "envelope.csv")
    W = E[(E.x_min > 0) & (E.status != "none")]  # a window that opens above the chlorine cap is no window
    wrows = [{"Composition": r.archetype.replace("waw3_", "").replace(US, "US residual (EPA)"), "Plastic": r.plastic.replace(US, "US resin mix"),
              "Capture": "yes" if r.ccs else "no", "Accounting and counterfactual": MNAME.get(r.method, r.method), "Target": TLAB[r.target],
              "Window from (%)": f"{100 * r.x_min:.1f}", "Window to (%)": f"{100 * min(r.x_max, r.x_cl):.1f}",
              "Limit by equation (20)": f"{100 * r.x_eq20:.1f}"} for _, r in W.iterrows()]
    G = pd.read_csv(R / "rev_grid_check.csv")
    grows = [{"Baseline": BASE[r.archetype], "Accounting and counterfactual": MNAME.get(r.method, r.method), "Target": TLAB[r.target],
              "Draws": int(r.n_draws), "Largest change in limit, 5-pp vs 0.5-pp grid (pp)": f"{100 * r["max_abs_diff_eq20_5pp_exact_vs_0.5pp_exact"]:.3f}",
              "Draws whose class changes": int(r.n_class_mismatch), "Windows found (5-pp / 0.5-pp grid)": f"{int(r.n_windows_5pp)} / {int(r["n_windows_0.5pp"])}",
              "Largest interpolation error (pp)": f"{100 * r["max_abs_diff_grid_interp_vs_0.5pp_exact"]:.2f}",
              "Median limit (%)": f"{100 * r["p50_0.5pp"]:.1f}"} for _, r in G.iterrows()]
    add(["## Supplementary Table 11 | Classes of the blending limit, windows and the root-finding check", "",
         "a, Monte Carlo draws (2,000 per row, US resin mix) by class: from zero, the fuel meets the target at 0% plastic and the limit is the first "
         "crossing of the threshold or the chlorine cap; window, MSW alone misses the target but a range of larger shares meets it, and the "
         "limit counts as zero under equation (20); none, no share up to the cap meets the target. The last column gives the largest difference, "
         "over all draws, between linear interpolation on the 5-point grid and the limit found by root-finding on the model (Brent's method, "
         "tolerance 0.005 percentage points), which is the limit reported everywhere.", "",
         md_table(pd.DataFrame(rows)), "",
         "b, Windows in the central case (any composition and polymer). The bounds are reported; the limit under equation (20) is zero.", "",
         md_table(pd.DataFrame(wrows)), "",
         "c, Check on the grid: 400 Monte Carlo draws evaluated on a 0.5-point grid as well as the 5-point grid, with capture.", "",
         md_table(pd.DataFrame(grows)), ""])

    # ---------------- Supplementary Table 12
    F = pd.read_csv(R / "rev_plastic_fate.csv")
    FL = {"landfill": "landfill", "incineration": "incineration", "us_mix": "US fate mix"}
    frows = []
    for (mf, pf), g in F.groupby(["msw_fate", "plastic_fate"], sort=False):
        row = {"MSW otherwise": FL[mf], "Added plastic otherwise": FL[pf]}
        for a in (US, US14):
            for t in TORDER:
                r = g[(g.archetype == a) & (g.target == t)].iloc[0]
                row[f"{TLAB[t]}, {BASE[a]}"] = lim(r.x_star, r.status, r.x_carbon)
        frows.append(row)
    add(["## Supplementary Table 12 | Blending limits when the fate of the added plastic differs from that of the MSW", "",
         "Physical accounting with capture, US resin mix; blending limit in wt% of plant feed for each target and baseline. The MSW "
         "counterfactual and the plastic counterfactual of equation (12) are set independently (ω~M~ and ω~P~). Rows where the two fates are "
         "equal reproduce Table 3. (Cl): the chlorine cap binds, with the limit set by carbon intensity alone in brackets.", "",
         md_table(pd.DataFrame(frows)), ""])

    # ---------------- Supplementary Table 13
    S = pd.read_csv(R / "rev_plant_settings.csv")
    S = S[S.plastic == US]
    order = list(dict.fromkeys(S.setting))
    lab = dict(zip(S.setting, S.label))
    srows = []
    for s in order:
        g = S[S.setting == s]
        r0 = g[g.archetype == US].iloc[0]
        row = {"Setting": lab[s].replace("CO2", "CO₂").replace("CH4", "CH₄"),
               "Jet (MJ per kg dry feed)": f2(r0.jet_MJ_per_kg_dry_x0), "Feed C to liquids (%)": f1(100 * r0.carbon_to_liquids_x0),
               "AGR CO₂ (kg per kg dry feed)": f2(r0.agr_CO2_kg_per_kg_dry_x0)}
        for m, t in (("CI_none", "50%"), ("CI_landfill", "50%"), ("CI_us_mix", "50%"), ("corsia_actual_lec", "CORSIA 10%")):
            vals = []
            for a in (US, US14):
                r = g[(g.archetype == a) & (g.method == m) & (g.target == t)].iloc[0]
                vals.append(lim(r.x_star, r.status))
            row[f"{MNAME[m].replace(' (central reading)', '')}, {TLAB[t]} (EPA / ¹⁴C)"] = " / ".join(vals)
        srows.append(row)
    crow = []
    C = S[S.setting == "commercial"]
    for m in ["CI_none", "CI_landfill", "CI_incineration", "CI_us_mix", "corsia_default_lec", "corsia_actual_lec", "corsia_actual_lec_biocredit"]:
        for a in (US, US14):
            row = {"Baseline": BASE[a], "Accounting and counterfactual": MNAME[m],
                   "CI at 0% plastic (g CO₂e MJ⁻¹)": f1(C[(C.archetype == a) & (C.method == m)].CI_at_0.iloc[0])}
            for t in TORDER:
                r = C[(C.archetype == a) & (C.method == m) & (C.target == t)]
                row[TLAB[t]] = lim(r.x_star.iloc[0], r.status.iloc[0], r.x_carbon.iloc[0]) if len(r) else "–"
            crow.append(row)
    D = pd.read_csv(R / "rev_dominance_summary.csv")
    drows = [{"Setting": lab.get(r.setting, r.setting).replace("CO2", "CO₂").replace("CH4", "CH₄"),
              "Spread across PE, PP, PS and PET, landfill, 50% below 89 (pp)": f1(100 * r.spread_across_polymers_landfill_50),
              "Spread across counterfactuals and rule books, US resin mix, carbon-only limits (pp)": f1(100 * r.spread_across_rules_and_counterfactuals_US_mix)}
             for _, r in D.iterrows()]
    L = pd.read_csv(R / "rev_refinery_light_ends.csv")
    piv = L.pivot_table(index="ft_CH4_sel", columns="ft_alpha", values="jet_MJ_per_kg_dry")
    PS = S
    lrows = [{"FT methane selectivity (%)": f"{100 * s:.1f}", **{f"Jet, α = {a:g} (MJ per kg dry feed)": f"{piv.loc[s, a]:.3f}" for a in piv.columns}}
             for s in piv.index]
    H = pd.read_csv(R / "rev_ft_h2_limited.csv")
    share_alpha = L.share_MC_draws_yield_responds_to_alpha.iloc[0]
    add(["## Supplementary Table 13 | Plant settings and the blending limit", "",
         "a, Each plant setting changed alone from the central case (US residual MSW, US resin mix, capture). Yields at 0% plastic on the EPA "
         "baseline; limits in wt% of plant feed on the EPA and ¹⁴C-anchored baselines. (Cl): chlorine cap binds; (–): MSW alone misses the target. "
         "Slip scenarios: methane and tar after the reformer scale with the hydrocarbons in the raw gas (Methods), relative to MSW alone or to the "
         "biomass design case. Gasifier calibrated to the commercial plant: heat loss of the gasification block raised from 2% to "
         f"{100 * PS.heat_loss_commercial.dropna().iloc[0]:.1f}% of the feed's lower heating value, until the CO₂ share of the dry gas matches the "
         "commercial MSW gasifier of Figure 4a; the extra loss stands in for burning more of the gas.", "",
         md_table(pd.DataFrame(srows)), "",
         "b, Every limit of Table 3 with the gasifier calibrated to the commercial plant. Square brackets: limit set by carbon intensity alone "
         "where the chlorine cap binds.", "",
         md_table(pd.DataFrame(crow)), "",
         "c, Spread of the limit across polymers and across counterfactuals and rule books under selected plant settings (EPA baseline, capture). "
         "PVC is excluded from the polymer spread because chlorine holds it below 1%.", "",
         md_table(pd.DataFrame(drows)), "",
         f"d, Jet yield at 0% plastic against FT methane selectivity and chain-growth probability (EPA baseline). The refinery split fixes the "
         f"product yields while the FT methane and C₂ fit within the refinery's fuel-gas share; beyond that the liquid yield falls. "
         f"{100 * share_alpha:.1f}% of Monte Carlo draws fall in that region. The FT hydrogen limit binds in "
         f"{100 * H.share_draws_H2_limited_any_x.max():.0f}% of draws at any plastic share.", "",
         md_table(pd.DataFrame(lrows)), ""])

    # ---------------- Supplementary Table 14
    Wt = pd.read_csv(ROOT / "data" / "validation" / "epa_ghgrp_14c_weighting.csv")
    WLAB = {"n_samples": "Samples", "n_plants": "Plants", "n_plant_years": "Plant-years", "samples_per_plant_min_median_max": "Samples per plant (min, median, max)",
            "sample_median": "Median biogenic fraction, samples weighted equally (central case)", "sample_p25_p75": "Interquartile range, samples",
            "plant_median_of_medians": "Median of plant medians", "plant_medians_p25_p75": "Interquartile range of plant medians",
            "plant_medians_min_max": "Lowest and highest plant median", "plant_mean_of_means": "Mean of plant means",
            "plant_weighted_median": "Median, each plant weighted equally", "plant_weighted_p25_p75": "Interquartile range, each plant weighted equally",
            "plant_year_median_of_medians": "Median of plant-year medians", "plant_median_without_0.60_values": "Median of plant medians, reported 0.60 values left out",
            "bootstrap_95ci_plant_median": "Bootstrap 95% interval, median of plant medians (2,000 resamples of plants)",
            "bootstrap_95ci_sample_median_cluster": "Bootstrap 95% interval, sample median (plants resampled with all their samples)",
            "share_samples_at_or_above_0.594": "Share of samples at or above 0.594", "share_samples_without_0.60_at_or_above_0.594": "Share of samples at or above 0.594, reported 0.60 values left out",
            "share_plants_median_at_or_above_0.594": "Share of plants with median at or above 0.594", "median_by_year": "Median by reporting year"}
    wrows = [{"Statistic": WLAB.get(r.statistic, r.statistic), "Value": str(r.value).replace(" ", "; ") if r.statistic not in ("median_by_year", "source") else str(r.value)}
             for _, r in Wt.iterrows() if r.statistic != "source"]
    C14 = pd.read_csv(R / "rev_c14.csv")
    crows = []
    for _, r in C14.iterrows():
        if "critical" in r["item"] or pd.isna(r.plastic_factor):
            continue
        ILAB = {"median (central)": "Median of samples (central case)", "IQR upper biogenic": "75th percentile of samples",
                "IQR lower biogenic": "25th percentile of samples", "P95 biogenic": "95th percentile of samples", "P5 biogenic": "5th percentile of samples",
                "median without default 0.60 values": "Median of samples, reported 0.60 values left out", "plant median of medians": "Median of plant medians",
                "plant median of medians without 0.60 values": "Median of plant medians, reported 0.60 values left out",
                "highest facility mean": "Highest plant mean", "lowest facility mean": "Lowest plant mean"}
        crows.append({"Biogenic fraction of combusted MSW carbon": ILAB.get(r["item"], r["item"]),
                      "Value": f"{r.biogenic_fraction_measured:.3f}", "Plastic factor": f"{r.plastic_factor:.2f}",
                      "Fossil share of plant-feed carbon at 0%": f"{r.fossil_C_share_plant_feed_x0:.3f}",
                      "CORSIA default value with LEC at 0% (g CO₂e MJ⁻¹)": f1(r["CI0|corsia_default_lec|CORSIA 10%"]),
                      "No counterfactual, 50% below 89": lim(r["xstar|CI_none|50%"], r["status|CI_none|50%"]),
                      "Landfill, 50% below 89": lim(r["xstar|CI_landfill|50%"], r["status|CI_landfill|50%"]),
                      "US fate mix, 50% below 89": lim(r["xstar|CI_us_mix|50%"], r["status|CI_us_mix|50%"]),
                      "CORSIA default value with LEC": lim(r["xstar|corsia_default_lec|CORSIA 10%"], r["status|corsia_default_lec|CORSIA 10%"]),
                      "CORSIA actual value with LEC": lim(r["xstar|corsia_actual_lec|CORSIA 10%"], r["status|corsia_actual_lec|CORSIA 10%"])})
    crit = C14[C14.item.str.contains("critical")].iloc[0]
    tr = C14.iloc[:2]
    add(["## Supplementary Table 14 | ¹⁴C measurements: weighting and propagation to the limit", "",
         f"a, Biogenic fraction of CO₂ from US waste-to-energy plants (EPA GHGRP Subpart C, {ref('o38')}), filtered as in Methods.", "",
         md_table(pd.DataFrame(wrows)), "",
         "b, The ¹⁴C-anchored composition recalibrated to each measured biogenic fraction (plastic share of MSW scaled by the plastic factor) and "
         "the resulting limits with capture, US resin mix. The calibration uses EPA's composition of combusted waste (fossil share of carbon "
         f"{tr.fossil_C_share.iloc[1]:.3f} before calibration); the plant feed uses EPA's composition of landfilled waste ({tr.fossil_C_share.iloc[0]:.3f}). "
         f"MSW alone meets the CORSIA threshold under the default value with the landfill emissions credit when its carbon is at least "
         f"{100 * crit.biogenic_fraction_measured:.1f}% biogenic. Swiss plants: {ref('o54')}. (Cl): chlorine cap binds; (–): MSW alone misses the target.", "",
         md_table(pd.DataFrame(crows)), ""])

    # ---------------- Supplementary Table 15
    NB = pd.read_csv(ROOT / "data" / "raw" / "chlorine" / "nbs1985_component_chlorine.csv", comment="#")
    nrows = [{"Component in this model": r.component.replace("_", " "), "Baltimore County, MD": f2(r.Cl_low), "Brooklyn, NY": f2(r.Cl_high),
              "Mean": f2(r.Cl_central), "Source": r.source} for _, r in NB.iterrows()]
    CC = pd.read_csv(R / "rev_cl_components.csv")
    SETL = {"low": "Baltimore County values", "central": "Mean of the two cities", "high": "Brooklyn values"}
    ccrows = []
    for s, g in CC.groupby("setting", sort=False):
        row = {"Component chlorine": SETL[s], "Combusted MSW, Cl (wt% dry)": f2(100 * g.combusted_MSW_Cl_dry.iloc[0]),
               "Plant feed at 0%, Cl (wt% dry)": f2(100 * g.plant_feed_Cl_dry_x0.iloc[0])}
        for _, r in g.iterrows():
            row[f"{'US fate mix' if r.method == 'CI_us_mix' else 'Landfill'}, 50% below 89, {BASE[r.archetype]}"] = lim(r.x_star, r.status, r.x_carbon)
            if r.method == "CI_us_mix":
                row[f"Chlorine cap, {BASE[r.archetype]} (%)"] = f1(100 * r.x_cl)
        ccrows.append(row)
    CAL = pd.read_csv(R / "chlorine_calibration.csv")
    def _cl(c):
        if c.startswith("non-plastic share"):
            v = float(c.split()[-1])
            return f"Non-plastic components supply {100 * v:.0f}% of the chlorine" + (" (Brooklyn; central value)" if abs(v - 0.48) < 1e-9 else " (end of sampled range)")
        return "All of Brooklyn's non-plastic chlorine (0.43 wt% of dry waste) placed on the organic components"
    calrows = [{"Case": _cl(r.case), "Common chlorine of non-plastic components (wt% dry)": f2(r.organic_Cl_wt_pct_dry),
                "Combusted MSW, Cl (wt% dry)": f2(r.US_combusted_MSW_Cl_wt_pct_dry), "Chlorine cap (% plastic)": f1(r.chlorine_cap_plastic_pct)}
               for _, r in CAL.iterrows()]
    add(["## Supplementary Table 15 | Chlorine of non-plastic MSW components", "",
         f"a, Total chlorine of sorted MSW components, wt% on a dry basis (National Bureau of Standards, {ref('o26')}; the report states that its "
         "mass-percent values are on a dry basis). NBS reports a combined wood and vegetable fraction, applied here to food and yard waste; wood keeps its "
         "own value; rubber, leather and nappies were not sorted and keep the common value in every setting.", "",
         md_table(pd.DataFrame(nrows)), "",
         "b, Limits with capture and the US resin mix when these component values replace the common value. (Cl): the chlorine cap binds, with the "
         "limit set by carbon intensity alone in brackets.", "",
         md_table(pd.DataFrame(ccrows)), "",
         f"c, Derivation of the common value: the chlorine content of the non-plastic components at which they supply a given share of the "
         f"chlorine of US combusted MSW, the rest coming from plastics. NBS measured 48% in Brooklyn (total 0.89 wt%, plastics 0.46 wt%) and about "
         f"70% in Baltimore County (total 0.45 wt%, plastics 0.14 wt%) ({ref('o26')}); 30% and 60% bound the sampled range. The last row places all of "
         f"Brooklyn's non-plastic chlorine on the organic components, although 0.13 wt% of the dry waste was in street fines, which this model "
         f"counts as inert; it is an upper bound.", "",
         md_table(pd.DataFrame(calrows)), ""])

    # ---------------- Supplementary Table 16
    LR = pd.read_csv(R / "rev_landfill_regime.csv")
    RL = {"sanitary_moderate": "Managed, moderate gas collection (central)", "managed_no_gas": "Managed, no gas collection",
          "dumpsite": "Unmanaged dumpsite", "matched": "Matched: weighted by the group's disposal shares"}
    lrows = []
    for _, r in LR.iterrows():
        lrows.append({"Income group": r.group, "Countries": int(r.n_countries),
                      "Disposal shares: dumpsite / managed without gas / sanitary with gas": f"{r.share_dumpsite:.2f} / {r.share_managed_no_gas:.2f} / {r.share_sanitary_lfg:.2f}",
                      "Landfill regime": RL[r.regime], "Weight": "–" if pd.isna(r.weight) else f"{r.weight:.2f}",
                      "CI at 0% (g CO₂e MJ⁻¹)": f1(r.CI_at_0), "Limit, landfill, 50% below 89": lim(r.x_star, r.status, r.x_star_carbon_only)})
    add(["## Supplementary Table 16 | Landfill regime matched to each income group", "",
         f"What a Waste 3.0 country data ({ref('o8')}): shares of landfilled waste sent to open dumpsites, controlled or unspecified landfills "
         "(managed, no gas collection) and sanitary landfills with gas collection, averaged over the countries of each income group that report "
         "them. The matched counterfactual weights the three regimes by these shares. Physical accounting, capture, US resin mix, the group's own "
         "composition. (Cl): the chlorine cap binds, with the limit set by carbon intensity alone in brackets.", "",
         md_table(pd.DataFrame(lrows)), ""])

    # ---------------- Supplementary Table 17
    T = pd.read_csv(R / "rev_tea_at_limits.csv")
    CF = {"CI_none": "No counterfactual", "CI_landfill": "Landfill", "CI_us_mix": "US fate mix"}
    trows = [{"Baseline": BASE[r.archetype], "Counterfactual": CF[r.method], "Limit, 50% below 89 (%)": lim(r.x_star, r.status),
              "Fossil jet price (USD GJ⁻¹)": f1(r.fossil_jet_price), "Selling price at 0% (USD GJ⁻¹)": f2(r.MFSP_x0),
              "Selling price at the limit (USD GJ⁻¹)": f2(r.MFSP_xstar), "CI at 0% (g CO₂e MJ⁻¹)": f1(r.CI_x0),
              "CI at the limit (g CO₂e MJ⁻¹)": f1(r.CI_xstar), "Abatement cost at 0% (USD t⁻¹ CO₂e)": f"{r.abatement_x0:.0f}",
              "Abatement cost at the limit (USD t⁻¹ CO₂e)": f"{r.abatement_xstar:.0f}"} for _, r in T.iterrows()]
    SW = pd.read_csv(R / "rev_tea_sweep.csv")
    BE = SW[SW.breakeven_plastic_price.notna()]
    TF = {-93.1: "Northeast (highest regional)", -62.6: "US average", -47.6: "Southeast (lowest regional)"}
    berows = [{"Baseline": BASE[r.archetype], "Tipping fee (USD t⁻¹)": f"{-r.tipping_fee:.1f}", "Region": TF.get(round(r.tipping_fee, 1), ""),
               "Break-even plastic price (USD t⁻¹)": f"{r.breakeven_plastic_price:.0f}".replace("-", "−")} for _, r in BE.iterrows()]
    sw = SW[SW.plastic_price.notna()]
    add(["## Supplementary Table 17 | Costs at the blending limits and the break-even price of plastic", "",
         "a, Minimum jet selling price with capture (10% internal rate of return, 2023 US dollars) and CO₂ abatement cost relative to fossil jet "
         "(89 g CO₂e MJ⁻¹) at no plastic and at the limit for 50% below 89, with the 2023 and 2024 US Gulf Coast jet prices "
         f"({ref('o30')}). (Cl): the limit is set by the chlorine cap.", "",
         md_table(pd.DataFrame(trows)), "",
         "b, Plastic price (USD per tonne as received, delivered) at which 20% plastic leaves the selling price unchanged, for the tipping fee "
         f"that the displaced MSW would have paid ({ref('o28')}). Below this price plastic lowers the selling price; above it, raises it. "
         f"The grid of Figure 13b spans plastic prices of {sw.plastic_price.min():.0f} to {sw.plastic_price.max():.0f} USD t⁻¹ and tipping fees "
         f"of {-sw.tipping_fee.max():.1f} to {-sw.tipping_fee.min():.1f} USD t⁻¹.", "",
         md_table(pd.DataFrame(berows)), ""])

    # ---------------- Supplementary Table 18
    CV = pd.read_csv(R / "rev_convergence.csv")
    MCc = CV[CV.analysis == "Monte Carlo"]

    def clab(c):
        p = c.split("|")
        a, m, t = p[0], p[-2], p[-1]
        return f"{BASE[a]}, {MNAME.get(m, m).replace(' (central reading)', '')}, {TLAB.get(t, t)}"

    mrows = [{"Case": clab(r.case), "Draws": int(r.N), "5th percentile (%)": f"{100 * r.p5:.1f}", "Median (%)": f"{100 * r.p50:.1f}",
              "95th percentile (%)": f"{100 * r.p95:.1f}"} for _, r in MCc.iterrows()]
    SO = CV[CV.analysis == "Sobol"].copy()
    top = SO[SO.N == SO.N.max()].sort_values("ST", ascending=False).groupby("case").head(3)
    keep = set(zip(top.case, top.param))
    SO = SO[[(c, p) in keep for c, p in zip(SO.case, SO.param)]]
    srows2 = []
    for (c, p), g in SO.groupby(["case", "param"], sort=False):
        row = {"Case": clab(c) if "CI@" not in c else clab(c.replace("CI@x=0.2", "50%")).rsplit(",", 1)[0] + ", CI at 20% plastic",
               "Input": p.split(":")[-1]}
        for _, r in g.sort_values("N").iterrows():
            row[f"N = {int(r.N)}"] = f"{r.ST:.3f}"
        srows2.append(row)
    add(["## Supplementary Table 18 | Convergence of the Monte Carlo and Sobol estimates", "",
         "a, Percentiles of the blending limit (with capture, US resin mix) from the first N of the 2,000 Monte Carlo draws.", "",
         md_table(pd.DataFrame(mrows)), "",
         "b, Total-order Sobol indices of the three leading inputs of each case from the first N base samples of the Sobol sequence "
         "(N(D + 2) model evaluations each).", "",
         md_table(pd.DataFrame(srows2)), ""])

    # ---------------- Supplementary Table 19
    CO = pd.read_csv(R / "rev_correlated_composition.csv")
    corows = [{"Case": clab(r.case), "Sampling": r.sampling, "Draws": int(r.n), "5th percentile (%)": f"{100 * r.p5:.1f}",
               "Median (%)": f"{100 * r.p50:.1f}", "95th percentile (%)": f"{100 * r.p95:.1f}"} for _, r in CO.iterrows()]
    r0 = CO.iloc[0]
    add(["## Supplementary Table 19 | Independent and jointly sampled waste composition", "",
         "Blending limit with capture and the US resin mix. Independent factors: the food and plastic shares are scaled independently and the "
         "composition renormalised (as in the Monte Carlo analysis). Dirichlet: the whole composition is drawn jointly from a Dirichlet distribution "
         f"centred on the nominal composition with concentration {r0.concentration:.0f}, chosen so that the coefficient of variation of the food share "
         f"({r0.food_share_cv_dirichlet:.3f}) matches that of the sampled food-share factor (after renormalisation the independent sampling "
         "gives the food share itself a somewhat smaller coefficient of variation); the plastic share then has a coefficient of variation of "
         f"{r0.plastic_share_cv_dirichlet:.3f}. Other inputs at their central values.", "",
         md_table(pd.DataFrame(corows)), ""])

    # ---------------- Supplementary Table 20
    SB = pd.read_csv(R / "sobol.csv")
    pairs = [(c, c.rsplit("|", 1)[0] + "|CI@x=0.2") for c in SB.case.unique() if "CI@" not in c]
    rows20 = []
    for c_lim, c_ci in pairs:
        a = SB[SB.case == c_lim].set_index("param")
        b = SB[SB.case == c_ci].set_index("param")
        params_ = list(dict.fromkeys(list(a.ST.sort_values(ascending=False).index[:5]) + list(b.ST.sort_values(ascending=False).index[:5])))
        for p in params_:
            rows20.append({"Case": clab(c_lim), "Input": p,
                           "ST of the limit (95% interval)": f"{a.loc[p, 'ST']:.3f} ({a.loc[p, 'ST_lo']:.3f}–{a.loc[p, 'ST_hi']:.3f})".replace("-0.", "−0."),
                           "ST of CI at 20% plastic (95% interval)": f"{b.loc[p, 'ST']:.3f} ({b.loc[p, 'ST_lo']:.3f}–{b.loc[p, 'ST_hi']:.3f})".replace("-0.", "−0.")})
    add(["## Supplementary Table 20 | What drives the blending limit and what drives carbon intensity", "",
         "Total-order Sobol indices (Jansen estimator, 1,024 base samples, 95% intervals from 500 bootstrap resamples) of the blending limit and of "
         "the jet carbon intensity at a fixed 20% plastic, from the same model evaluations, for each case: the five leading inputs of either "
         "quantity. Input names as in Supplementary Table 7.", "",
         md_table(pd.DataFrame(rows20)), ""])

    # ---------------- Supplementary Table 21
    N = json.load(open(R / "numbers.json"))
    S0 = S[(S.archetype == US) & (S.method == "CI_none") & (S.target == "50%")].set_index("setting")
    b21 = [
        {"Design": "This model, central case", "Feed and gasifier": "US residual MSW (EPA composition), oxygen-blown fluidised bed and autothermal reformer, low-temperature FT",
         "Liquid fuels (% of feed LHV)": f"{100 * N['plant_MSW_only']['liq_LHV_eff']:.1f}", "Feed carbon to liquids (%)": f1(100 * S0.loc['central', 'carbon_to_liquids_x0']),
         "Basis": "this work; jet " + f2(S0.loc['central', 'jet_MJ_per_kg_dry_x0']) + " MJ per kg dry feed"},
        {"Design": "This model, gasifier calibrated to the commercial plant", "Feed and gasifier": "as above, CO₂ share of the gas matched to the commercial MSW gasifier",
         "Liquid fuels (% of feed LHV)": f1(100 * S0.loc['commercial', 'liquids_MJ_per_kg_dry_x0'] / S0.loc['central', 'liquids_MJ_per_kg_dry_x0'] * N['plant_MSW_only']['liq_LHV_eff']),
         "Feed carbon to liquids (%)": f1(100 * S0.loc['commercial', 'carbon_to_liquids_x0']), "Basis": "this work (Supplementary Table 13)"},
        {"Design": "Swanson et al. 2010, low-temperature design", "Feed and gasifier": "corn stover, oxygen-blown fluidised bed, FT",
         "Liquid fuels (% of feed LHV)": "about 37", "Feed carbon to liquids (%)": "–",
         "Basis": f"computed from the reported 32.3 million gallons of gasoline equivalent per year at 2,000 t d⁻¹ dry over 310 days and 17.05 MJ kg⁻¹ ({ref('o19')})"},
        {"Design": "PNNL-39858 (2026), MSW case 1", "Feed and gasifier": "MSW, plasma gasification, olefin oligomerisation to jet",
         "Liquid fuels (% of feed LHV)": "36.4", "Feed carbon to liquids (%)": "39.3", "Basis": f"reported; imported power ({ref('pnnl26')})"},
        {"Design": "Zhang et al. 2025", "Feed and gasifier": "commercial MSW-to-jet plants (gasification–FT)",
         "Liquid fuels (% of feed LHV)": "–", "Feed carbon to liquids (%)": "33 (to jet)", "Basis": f"reported in the Supplementary Information ({ref('o9')})"},
        {"Design": "Suresh et al. 2018", "Feed and gasifier": "US MSW, conventional gasification–FT",
         "Liquid fuels (% of feed LHV)": "50–57", "Feed carbon to liquids (%)": "–", "Basis": f"reported ({ref('o12')})"},
    ]
    add(["## Supplementary Table 21 | Fuel yield and carbon recovery against published designs", "",
         "Liquid fuels as a share of the lower heating value of the dry feed and feed carbon recovered in liquid fuels, at no added plastic.", "",
         md_table(pd.DataFrame(b21)), ""])

    # ---------------- Supplementary Table 22
    LG = pd.read_csv(R / "rev_ledger.csv")
    def cell(v):
        try:
            return f1(float(v))
        except (TypeError, ValueError):
            return "not counted" if (v is None or (isinstance(v, float) and pd.isna(v)) or str(v) in ("", "nan", "None")) else str(v)
    lgrows = []
    for _, r in LG.iterrows():
        lgrows.append({"Plastic (%)": f"{100 * r.x:.0f}", "Item": r["item"].replace("CO2", "CO₂").replace("(e_u)", "(*e*~u~)"), "Physical (landfill counterfactual)": cell(r.physical),
                       "CORSIA actual value with LEC (central reading)": cell(r.corsia), "EU biofuel part": cell(r.eu_bio), "EU RCF part": cell(r.eu_rcf)})
    add(["## Supplementary Table 22 | Accounting ledger", "",
         "Every emission item of the central case (US residual MSW, EPA composition, US resin mix, capture, waste otherwise landfilled) under "
         "each accounting method, g CO₂e per MJ of jet fuel; each column sums, to rounding, to the carbon intensity that the model reports (Total). "
         "‘–’: the item does not exist in that method or is treated as carbon neutral. Physical accounting allocates plant items over the liquid fuels by energy and credits exported "
         "power by displacement; CORSIA and EU allocate over liquids and exported power. The EU biofuel part treats all carbon as biogenic "
         "(stored CO₂ is a removal); the RCF part treats all carbon as fossil and has no landfill credit (equations (13)–(16)).", "",
         md_table(pd.DataFrame(lgrows)), ""])

    # ---------------- Supplementary Table 23
    U = [
        ("CI, I_def, I_act, I_bio, I_RCF, LCEF", "carbon intensity or life-cycle value of jet fuel", "g CO₂e MJ⁻¹", "8, 13, 15"),
        ("E_jet, E_liq, E_k", "lower heating value of jet fuel, of all liquid fuels, of feed component k", "MJ per kg dry plant feed", "8, 13, 15, 16"),
        ("W_net, W_exp", "net and exported electricity", "MJ per kg dry plant feed (÷3.6 for kWh)", "9, 13, 14, 15"),
        ("e_i, e_i^C, e_com", "emission items", "kg CO₂e per kg dry plant feed", "8, 9, 13, 15"),
        ("e_comb", "fossil CO₂ from burning the fuel", "kg CO₂ per kg dry plant feed", "8, 13"),
        ("e_TD", "fuel transport and distribution", "g CO₂e MJ⁻¹", "8, 13, 15"),
        ("e_u, e_ex-use, e_rigid", "EU items for fuel combustion, avoided existing use and lost incinerator power", "g CO₂e MJ⁻¹", "15"),
        ("C_fuels, C_AGR, C_flue (superscript f or b: fossil or biogenic)", "carbon in fuels, AGR CO₂ and flue gas", "mol C per kg dry plant feed", "8, 9, 13, 15"),
        ("M_CO₂", "molar mass of CO₂ (0.044009)", "kg mol⁻¹", "8, 9, 12, 13, 15"),
        ("M_CH₄/M_C, M_CO₂/M_C", "molar-mass ratios (16.04/12.011, 44.009/12.011)", "–", "11, 12"),
        ("φ_jet", "jet share of fuel carbon", "–", "8, 13, 15"),
        ("m_M, m_P", "raw MSW (wet, before recovery) and added plastic (as received)", "kg per kg dry plant feed", "9, 10, 12"),
        ("m′_j, m_j^dry, m_M^dry, m_ar", "residual MSW or plastic as received and dry; dry raw MSW; as-received feed", "kg per kg dry plant feed", "12, 14, 15"),
        ("m_ash", "ash leaving the plant", "kg per kg dry plant feed", "9"),
        ("e_coll,M, e_coll,P, e_op, e_ash, e_TS", "collection of MSW and of plastic, landfill operation, ash disposal, CO₂ transport and storage", "kg CO₂e per kg (of waste, ash or CO₂)", "9, 10, 12"),
        ("e_chem", "chemicals and catalysts", "kg CO₂e per MJ of liquid fuel", "9"),
        ("EF_grid", "grid emission factor", "kg CO₂e kWh⁻¹", "9, 10, 12, 14, 15"),
        ("Γ_cf, Γ_LF, Γ_WtE, Γ_mix", "counterfactual credits", "kg CO₂e per kg dry plant feed", "9, 10, 12"),
        ("Γ_el", "landfill-gas power credit in the CORSIA landfill emissions credit", "kg CO₂e per kg dry raw MSW", "14"),
        ("e_AGR", "AGR CO₂ item, vented or captured", "kg CO₂e per kg dry plant feed", "9"),
        ("μ_CH₄^em, μ_CH₄^cap, μ_CO₂,st", "methane emitted and captured, CO₂ equivalent of stored carbon", "kg per kg wet raw MSW", "10, 11"),
        ("x_k, C_k^b", "dry mass and biogenic carbon of component k", "kg per kg wet raw MSW", "11"),
        ("D_k, G_k", "decomposed carbon and methane generated by component k", "kg C, kg CH₄ per kg wet raw MSW", "11"),
        ("DOC_k, DOC_f,k", "degradable organic carbon and the fraction of it that decomposes", "kg C per kg dry component; –", "11, 14"),
        ("W_k, q_k", "dry mass fraction of component k in raw MSW; methane generated", "–; kg CH₄ per kg dry raw MSW", "14"),
        ("CH₄^n, CO₂^n, CO₂^s", "net methane, CO₂ from its oxidation, stored CO₂ (CORSIA)", "kg per kg dry raw MSW", "14"),
        ("LEC", "landfill emissions credit", "g CO₂e MJ⁻¹", "13, 14"),
        ("LHV_CH₄, LHV_ar,j", "heating value of methane (50) and of the waste as received", "MJ kg⁻¹", "10, 12"),
        ("13.9", "energy content of methane in the CORSIA methodology", "kWh kg⁻¹", "14"),
        ("GWP", "global warming potential of methane (28)", "kg CO₂e per kg CH₄", "10, 14"),
        ("η_LFG, η_WtE, η_k", "landfill-gas power efficiency, incinerator net electrical efficiency, gas-collection efficiency", "–", "10, 11, 12, 14"),
        ("MCF, F, OX, β, λ, s_f, s_c, s_LF", "methane correction factor, methane fraction, oxidation, carbon in bottom ash, storage switch, decay and collection scales, LEC share", "–", "10, 11, 12, 14"),
        ("c_j, b_j, b, s_b", "dry carbon content; biogenic share of carbon; biogenic share of feed carbon; biogenic share of input energy", "kg kg⁻¹; –", "12, 13, 16"),
        ("ω_j, f_LF^j, f_WtE^j", "landfilled share of landfilled plus incinerated waste; national shares", "–", "12"),
        ("1_CCS, S_EU", "1 with capture, else 0; share of the fuel counted towards EU targets", "–", "15, 16"),
    ]
    U = [(sym_md(a), b, c, d) for a, b, c, d in U]
    add(["## Supplementary Table 23 | Symbols and units of equations (8)–(16)", "",
         "Every symbol of the life-cycle equations with its unit; ‘per kg dry plant feed’ refers to the dried blend entering the gasifier.", "",
         md_table(pd.DataFrame(U, columns=["Symbol", "Meaning", "Unit", "Equation"])), ""])

    # ---------------- Supplementary Table 24
    add(structural_table(R, md_table))

    # ---------------- Supplementary Note 1
    add(worked_note(R, md_table))
    return P


def _rng(vals):
    v = [100 * x for x in vals if x is not None and not pd.isna(x)]
    lo, hi = min(v), max(v)
    return f"{lo:.1f}–{hi:.1f}" if hi - lo >= 0.05 else f"{lo:.1f}"


def structural_table(R, md_table):
    M = pd.read_csv(R / "mc_xstar.csv").set_index(["archetype", "ccs", "method", "target"])
    E = pd.read_csv(R / "envelope.csv")
    Ec = E[(E.ccs == True) & (E.plastic == US)].set_index(["archetype", "method", "target"])  # noqa: E712
    SC = pd.read_csv(R / "scenarios.csv")
    PS = pd.read_csv(R / "rev_plant_settings.csv")
    C14 = pd.read_csv(R / "rev_c14.csv")
    FATE = pd.read_csv(R / "rev_plastic_fate.csv")
    CC = pd.read_csv(R / "rev_cl_components.csv")
    HV = pd.read_csv(R / "hv_check.csv")
    POL = E[(E.ccs == True) & (E.archetype == US) & (E.plastic.isin(["PE", "PP", "PS", "PET"]))]  # noqa: E712
    COLS = [("CI_landfill", "50%", "corsia_actual_landfill"), ("CI_us_mix", "50%", "CI_us_mix"), ("corsia_actual_lec", "CORSIA 10%", "corsia_actual_landfill")]
    HEAD = ["Landfill, 50% below 89", "US fate mix, 50% below 89", "CORSIA actual value with LEC, 80.1 (central reading)"]
    MC_M = {"corsia_actual_lec": "corsia_actual_lec"}
    rows = []

    def row(src, how, vals):
        rows.append({"Source of uncertainty": src, "Treatment": how, **dict(zip(HEAD, vals))})

    row("Central case (EPA baseline)", "–", [f"{100 * Ec.loc[(US, 'CI_landfill', '50%')].x_star:.1f}", f"{100 * Ec.loc[(US, 'CI_us_mix', '50%')].x_star:.1f} (Cl)",
                                            f"{100 * Ec.loc[(US, 'corsia_actual_landfill', 'CORSIA 10%')].x_star:.1f}"])
    mc = []
    for m, t, _ in COLS:
        r = M.loc[(US, True, m, t)]
        mc.append(f"{100 * r.p5:.1f}–{100 * r.p95:.1f}")
    row("84 process, economic, life-cycle and composition inputs", "sampled (Monte Carlo, 5th–95th percentiles)", mc)
    CO = pd.read_csv(R / "rev_correlated_composition.csv")
    dv = []
    for m, t, _ in COLS:
        key = f"{US}|{m}|{t}"
        r = CO[(CO.case == key) & CO.sampling.str.startswith("Dirichlet")]
        dv.append(f"{100 * r.p5.iloc[0]:.1f}–{100 * r.p95.iloc[0]:.1f}" if len(r) else "–")
    row("Joint sampling of the whole composition", "sampled (Dirichlet, 5th–95th percentiles, other inputs central)", dv)
    row("Fossil baseline of US waste (EPA material flow or ¹⁴C-anchored)", "both reported",
        [_rng([Ec.loc[(a, m2, t)].x_star for a in (US, US14)]) for m, t, m2 in [("", "50%", "CI_landfill"), ("", "50%", "CI_us_mix"), ("", "CORSIA 10%", "corsia_actual_landfill")]])
    c = C14[C14.item.isin(["IQR upper biogenic", "IQR lower biogenic", "P95 biogenic", "P5 biogenic"])]
    row("Measured ¹⁴C spread (5th–95th percentiles of samples; ¹⁴C-calibrated compositions, not the EPA baseline)", "scenario",
        [_rng(c[f"xstar|{m}|{t}"]) for m, t in (("CI_landfill", "50%"), ("CI_us_mix", "50%"), ("corsia_actual_lec", "CORSIA 10%"))])
    row("Counterfactual (none, landfill, incineration, US fate mix)", "all reported",
        [_rng([Ec.loc[(US, f"CI_{cf}", "50%")].x_star for cf in ("none", "landfill", "incineration", "us_mix")])] * 2 +
        [_rng([Ec.loc[(US, k, "CORSIA 10%")].x_star for k in ("corsia_actual_none", "corsia_actual_landfill")])])
    fv = FATE[(FATE.archetype == US) & (FATE.target == "50%")]
    row("Fate of the added plastic set apart from the MSW (Supplementary Table 12)", "scenario",
        [_rng(fv[fv.msw_fate == "landfill"].x_star), _rng(fv[fv.msw_fate == "us_mix"].x_star), "not applicable"])
    lfs = SC[(SC.archetype == US) & SC.scenario.str.startswith("lf_")]
    row("Landfill decay model, gas collection, storage convention, landfill-gas power, dumpsite (Supplementary Fig. 2)", "scenarios",
        [_rng(list(lfs[(lfs.method == "CI_landfill")].x_star) + [Ec.loc[(US, 'CI_landfill', '50%')].x_star]),
         _rng(list(lfs[(lfs.method == "CI_us_mix")].x_star) + [Ec.loc[(US, 'CI_us_mix', '50%')].x_star]),
         _rng(list(lfs[(lfs.method == "corsia_actual_landfill")].x_star) + [Ec.loc[(US, 'corsia_actual_landfill', 'CORSIA 10%')].x_star])])
    cls = SC[(SC.archetype == US) & SC.scenario.isin(["cl_org_low", "cl_org_high"])]
    cc = CC[CC.archetype == US]
    row("Chlorine of non-plastic waste: sampled range as scenarios and measured component values", "scenarios",
        [_rng(list(cls[cls.method == "CI_landfill"].x_star) + list(cc[cc.method == "CI_landfill"].x_star)),
         _rng(list(cls[cls.method == "CI_us_mix"].x_star) + list(cc[cc.method == "CI_us_mix"].x_star)),
         _rng(list(cls[cls.method == "corsia_actual_landfill"].x_star))])
    cap = SC[(SC.archetype == US) & SC.scenario.isin(["cl_06", "cl_15"])]
    row("Chlorine specification (0.6 and 1.5 wt% instead of 1 wt%)", "scenarios",
        [_rng(cap[cap.method == m].x_star) for m in ("CI_landfill", "CI_us_mix", "corsia_actual_landfill")])
    ps = PS[(PS.archetype == US)]
    row("Plant settings: FT conversion, AGR removal, refinery, FT selectivity and chain growth, CH₄ and tar slip, calibrated gasifier (Supplementary Table 13)",
        "scenarios", [_rng(ps[(ps.method == "CI_landfill") & (ps.target == "50%")].x_star), _rng(ps[(ps.method == "CI_us_mix") & (ps.target == "50%")].x_star),
                      _rng(ps[(ps.method == "corsia_actual_lec")].x_star)])
    wg = SC[(SC.archetype == US) & SC.scenario.isin(["wgs_m100", "wgs_p100"])]
    row("Equilibrium approach of the shift (±100 K)", "scenarios", [_rng(wg[wg.method == m].x_star) for m in ("CI_landfill", "CI_us_mix", "corsia_actual_landfill")])
    hv = HV[(HV.archetype == US) & (HV.variant != "central")]  # the two alternatives; the central case is the row above
    row("Heating value of the waste (EPA reporting default, two ways; Supplementary Table 2)", "scenarios",
        [_rng(hv["xstar|CI_landfill|50%"]), _rng(hv["xstar|CI_us_mix|50%"]), _rng(hv["xstar|corsia_actual_lec|CORSIA 10%"])])
    row("Polymer (PE, PP, PS, PET instead of the US resin mix)", "all reported",
        [_rng(POL[(POL.method == "CI_landfill") & (POL.target == "50%")].x_star), _rng(POL[(POL.method == "CI_us_mix") & (POL.target == "50%")].x_star),
         _rng(POL[(POL.method == "corsia_actual_landfill") & (POL.target == "CORSIA 10%")].x_star)])
    bc = SC[(SC.archetype == US) & (SC.scenario == "bio_ccs_credit")]
    row("CORSIA reading of stored biogenic CO₂ (credited instead of not credited)", "alternative reading reported", ["not applicable", "not applicable",
        _rng([Ec.loc[(US, 'corsia_actual_landfill', 'CORSIA 10%')].x_star, Ec.loc[(US, 'corsia_actual_biocredit_landfill', 'CORSIA 10%')].x_star])])
    return ["## Supplementary Table 24 | Parameter and structural uncertainty side by side", "",
            "Range of the blending limit (wt% of plant feed; US residual MSW, EPA baseline unless the row says otherwise, US resin mix, capture) from each source of uncertainty, "
            "with the other inputs at their central values. Sampled inputs are given by the 5th–95th percentiles of the Monte Carlo draws; structural "
            "choices by the range over the scenarios or alternatives listed, which need not include the central case where every alternative "
            "moves the limit the same way. Where the chlorine cap binds the range "
            "includes the cap (27.2% on the EPA baseline).", "",
            md_table(pd.DataFrame(rows)), ""]


def worked_note(R, md_table):
    W = json.load(open(R / "worked_example.json"))
    pts = W["points"]
    X = [f"{100 * p['x']:.2f}%" for p in pts]

    def tab(rows):
        return md_table(pd.DataFrame(rows))

    feed = []
    for lab, fn in (("C (wt% dry)", lambda p: f"{p['feed']['dry_composition_wt_pct']['C']:.2f}"),
                    ("H (wt% dry)", lambda p: f"{p['feed']['dry_composition_wt_pct']['H']:.2f}"),
                    ("O (wt% dry)", lambda p: f"{p['feed']['dry_composition_wt_pct']['O']:.2f}"),
                    ("Cl (wt% dry)", lambda p: f"{p['feed']['dry_composition_wt_pct']['Cl']:.3f}"),
                    ("Ash (wt% dry)", lambda p: f"{p['feed']['dry_composition_wt_pct']['ash']:.2f}"),
                    ("Moisture of the blend as received (%)", lambda p: f"{100 * p['feed']['moisture_ar']:.1f}"),
                    ("LHV of dry feed (MJ kg⁻¹)", lambda p: f"{p['feed']['LHV_dry_MJ_kg']:.2f}"),
                    ("Fossil share of feed carbon", lambda p: f"{p['feed']['fossil_share_of_C']:.3f}"),
                    ("Raw MSW before recovery (kg)", lambda p: f"{p['feed']['kg_raw_MSW_per_kg_dry_feed']:.3f}"),
                    ("Added plastic as received (kg)", lambda p: f"{p['feed']['kg_plastic_ar_per_kg_dry_feed']:.3f}")):
        feed.append({"Quantity (per kg dry plant feed)": lab, **{x: fn(p) for x, p in zip(X, pts)}})
    carb = []
    CK = [("feed", "Carbon in feed"), ("fuels fossil", "to liquid fuels, fossil"), ("fuels biogenic", "to liquid fuels, biogenic"),
          ("AGR fossil", "to AGR CO₂ (stored), fossil"), ("AGR biogenic", "to AGR CO₂ (stored), biogenic"),
          ("flue fossil", "to flue gas, fossil"), ("flue biogenic", "to flue gas, biogenic")]
    for k, lab in CK:
        carb.append({"Carbon (mol per kg dry plant feed)": lab, **{x: f"{p['carbon_mol_per_kg_dry'][k]:.2f}" for x, p in zip(X, pts)}})
    carb.append({"Carbon (mol per kg dry plant feed)": "closure (feed − outputs)", **{x: f"{p['carbon_mol_per_kg_dry']['closure']:.1e}" for x, p in zip(X, pts)}})
    for k, lab in (("jet", "Jet fuel (MJ)"), ("all liquids", "All liquid fuels (MJ)"), ("net power", "Net power exported (MJ)")):
        carb.append({"Carbon (mol per kg dry plant feed)": lab, **{x: f"{p['products_MJ_per_kg_dry'][k]:.3f}" for x, p in zip(X, pts)}})
    lf = []
    for k in pts[0]["landfill_counterfactual_kg_CO2e_per_kg_dry"]:
        lf.append({"Landfill counterfactual, Γ~LF~ (kg CO₂e per kg dry plant feed)": k.replace("CH4", "CH₄").replace(" x GWP", " × GWP"),
                   **{x: f"{p['landfill_counterfactual_kg_CO2e_per_kg_dry'][k]:+.4f}".replace("-", "−") for x, p in zip(X, pts)}})
    lf.append({"Landfill counterfactual, Γ~LF~ (kg CO₂e per kg dry plant feed)": "Γ~LF~, sum (equation (10))",
               **{x: f"{p['landfill_counterfactual_total']:+.4f}".replace("-", "−") for x, p in zip(X, pts)}})
    IL = {"fuel_combustion_fossil": "fossil CO₂ from burning the jet fuel", "flue_fossil": "fossil CO₂ in flue gas",
          "agr_vent_fossil": "fossil AGR CO₂ vented", "ccs_biogenic_removal": "biogenic AGR CO₂ stored (removal)",
          "ccs_transport_storage": "CO₂ transport and storage", "msw_collection": "MSW collection",
          "plastic_collection_sorting": "plastic collection and sorting", "chemicals": "chemicals and catalysts", "ash": "ash disposal",
          "h2_import": "hydrogen import", "power": "exported power (displaced grid)", "counterfactual_credit": "landfill counterfactual, −Γ~LF~",
          "fuel_td": "fuel transport and distribution"}
    ci = []
    for k, lab in IL.items():
        ci.append({"Jet carbon intensity (g CO₂e MJ⁻¹)": lab, **{x: f"{p['CI_items_g_per_MJ_jet'].get(k, 0.0):+.2f}".replace("-", "−") for x, p in zip(X, pts)}})
    ci.append({"Jet carbon intensity (g CO₂e MJ⁻¹)": "CI, sum (equations (8) and (9))", **{x: f"{p['CI_sum_of_items']:.2f}" for x, p in zip(X, pts)}})
    p1 = pts[[i for i, p in enumerate(pts) if abs(p["x"] - W["x_star"]) < 1e-9][0]]
    i = p1["CI_items_g_per_MJ_jet"]
    return ["## Supplementary Note 1 | Worked example", "",
            "This note follows one case through the calculation: US residual MSW (EPA composition) with the US resin mix, capture of the AGR CO₂, "
            f"the waste otherwise landfilled, and the target of 50% below 89 g CO₂e MJ⁻¹ ({W['threshold']:.1f} g CO₂e MJ⁻¹). Values are written by "
            "`scripts/worked_example.py`, which checks that each sum equals the model's own result; columns give the plastic share of the plant feed.", "",
            "Step 1, feed. Adding plastic raises the carbon, hydrogen and chlorine of the dry feed and its fossil share of carbon, and lowers its oxygen, ash "
            "and moisture. The raw MSW per kilogram of dry feed falls as plastic replaces it.", "",
            tab(feed), "",
            "Step 2, carbon and products. Every carbon atom is tagged fossil or biogenic and leaves in the liquid fuels, the AGR CO₂ (stored with capture) "
            "or the flue gas of the boiler that burns the tail gas, char and tar; the closure is zero to machine precision.", "",
            tab(carb), "",
            "Step 3, counterfactual. The landfill credit of equation (10) is computed per kilogram of wet raw MSW from equation (11) and scaled by the raw "
            "MSW per kilogram of dry feed; added plastic earns only the avoided operation and the MSW collection burden.", "",
            tab(lf), "",
            "Step 4, carbon intensity. Plant items are shared between jet fuel and naphtha by energy (jet share of liquid energy "
            f"{p1['jet_share_of_liquid_energy']:.3f}), while the fossil CO₂ from burning the fuel stays with the fuel that carries the carbon (jet share of fuel "
            f"carbon {p1['jet_share_of_fuel_carbon']:.3f}). At the limit, burning the jet fuel ({i['fuel_combustion_fossil']:.1f}) and the fossil flue gas "
            f"({i['flue_fossil']:.1f}) dominate; the stored biogenic CO₂ ({i['ccs_biogenic_removal']:.1f}), exported power ({i['power']:.1f}) and the landfill "
            f"credit ({i['counterfactual_credit']:.1f}) offset them.", "",
            tab(ci), "",
            f"Step 5, limit. The carbon intensity is {pts[0]['CI_sum_of_items']:.2f} g CO₂e MJ⁻¹ with no plastic, below the threshold, and rises with the "
            f"plastic share; root-finding on the model gives the crossing at x* = {100 * W['x_star']:.2f}%. The dry feed reaches 1 wt% chlorine at "
            f"{100 * W['x_cl']:.2f}% plastic, above x*, so carbon intensity rather than chlorine sets the limit (Table 3: 17.8%).", ""]
