"""Supplementary Information, generated from the result and parameter files (no values typed by hand,
except the verbatim rule-text quotations in Table S1, which are copied from ICAO Document 07, Nov 2025).
Usage: python build_si.py [--md-only]  ->  P2_Supplementary_Information.docx, or results/si_tables.md with --md-only"""
import sys, json, re, subprocess
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))
from wsaf import uncertainty as uq, params

R = ROOT / "results"
N = json.load(open(R / "numbers.json"))
US, US14 = "us_residual_2018", "us_residual_2018_14C"
ARCH = {US: "US residual (EPA)", US14: "US residual (¹⁴C)", "waw3_HIC": "High income", "waw3_UMIC": "Upper-middle income",
        "waw3_LMIC": "Lower-middle income", "waw3_LIC": "Low income"}
MLAB = {"CI_us_mix": "Physical, US fate mix, 50% below 89", "CI_landfill": "Physical, otherwise landfilled, 50% below 89",
        "corsia_actual_landfill": "CORSIA actual value, 10% below 89 (central reading)"}


def tidy(v):
    """Typeset units and symbols that the data files write in ASCII."""
    s = str(v)
    for a, b in (("CO2e", "CO₂e"), ("CO2", "CO₂"), ("CH4", "CH₄"), ("H2O", "H₂O"), ("H2/CO", "H₂/CO"), ("H2S", "H₂S"),
                 ("NH3", "NH₃"), ("N2O", "N₂O"), ("C2H6", "C₂H₆"), ("C2H4", "C₂H₄"), ("O2", "O₂"), (" H2 ", " H₂ "), ("+-", "±"),
                 (">=", "≥"), ("<=", "≤"), ("deg C", "°C"), ("(59-49)/59", "(59 − 49)/59"), ("(1-DOCf)", "(1 − DOCf)"),
                 ("(1 - DOCf", "(1 − DOCf")):
        s = s.replace(a, b)
    s = re.sub(r"(?<![\w])14C", "¹⁴C", s)  # not inside identifiers such as textiles_14C
    s = re.sub(r"\bDOCf\b", "DOC~f~", s)
    s = re.sub(r"\bK_WGS\b", "*K*~WGS~", s)
    s = re.sub(r"(?<=[\w)\]%]) x (?=[\w(])", " × ", s)  # multiplication sign
    s = re.sub(r"(\d) C\b", r"\1 °C", s)
    s = re.sub(r"\bH2\b", "H₂", s)
    s = re.sub(r"\bN2\b", "N₂", s)
    s = s.replace(" -> ", " → ")
    # units: "MJ/kg" -> "MJ kg⁻¹", with a no-break space so that a unit never splits across lines
    s = re.sub(r"(?<=[A-Za-z0-9₂₄)])/(kg|t|h|d|GJ|MJ|kWh|MWh|mol|yr)\b", lambda m: f"\u00a0{m.group(1)}⁻¹", s)
    s = re.sub(r"(\d) %", r"\1%", s)
    s = re.sub(r"(below|above) (\d)", "\\1\u00a0\\2", s)  # keep "below 89" together
    return s


_NUM = json.load(open(HERE / "citation_numbers.json"))  # citation numbers of the revised main article
_BIB2O = {"icao_doc07": "o6", "ghgrp_c1": "o51", "eia2007": "o52", "doe2019": "o53", "nbs1985": "o26"}


def ref(k):
    """Reference number in the revised main article (keys: bibliography keys or o<n> = number in the submitted article)."""
    return f"ref. {_NUM[_BIB2O.get(k, k)]}"


def md_table(df, widths=None, raw=("Parameter", "Input", "File", "Component", "Region")):
    """Pipe table; `widths` (relative column widths) makes pandoc wrap long cells instead of breaking words."""
    cols = list(df.columns)
    STAT = {"TRUE": "sourced", "ASSUMPTION": "assumption", "DERIVED": "derived"}
    body = []
    for _, r in df.iterrows():
        cell = lambda c: ("" if pd.isna(r[c]) else str(r[c])) if c in raw else tidy("" if pd.isna(r[c]) else r[c])
        vals = [cell(c).replace("|", "/").replace("\n", " ") for c in cols]
        vals = [STAT.get(v, v) if c.lower() == "status" else v for c, v in zip(cols, vals)]
        vals = [re.sub(r"(?<![\w.\-/])-(?=\d)", "\u2212", v) for v in vals]  # true minus sign for negative numbers
        body.append(vals)
    heads = [tidy(c) for c in cols]
    # column widths from the content: never narrower than the longest word, otherwise in proportion to the text
    w = []
    for j, h in enumerate(heads):
        texts = [h] + [b[j] for b in body]
        longest = max([len(t) for x in texts[1:] for t in (x.split() or [""])] + [len(t) * 1.25 for t in h.split()])
        mean = sum(len(x) for x in texts[1:]) / max(1, len(texts) - 1)
        w.append(max(longest * 2.4 + 6, min(mean * 0.55, 38), 11))
    w = widths or w
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("-" * max(3, int(round(x))) for x in w) + "|"]
    out += ["| " + " | ".join(v) + " |" for v in body]
    return "\n".join(out)


def pct(v, st=None):
    s = f"{100 * v:.1f}"
    return s + (" (Cl)" if st == "chlorine" else " (–)" if st == "none" else "")


parts = ["# Supplementary Information",
         "",
         "**Plastic blending limits for sustainable aviation fuel from municipal solid waste**",
         "",
         "Joseph Amponsah^1^, Pallavi Dubey^1^, Jian Shi^2^, Mark Mba Wright^1\\*^",
         "",
         "^1^ Department of Mechanical Engineering, Iowa State University, Ames, IA, USA. ^2^ Department of Biosystems and "
         "Agricultural Engineering, University of Kentucky, Lexington, KY, USA.",
         "",
         "\\*Corresponding author: markmw@iastate.edu",
         "",
         "Reference numbers refer to the reference list of the main article. Every value in these tables is read from the "
         "model's parameter and result files by `scripts/si/build_si.py`. The blending limit is the largest share of added plastic "
         "(wt% of plant feed as received) at which the fuel still meets a target, with every smaller share also meeting it and the "
         "dry feed at or below 1 wt% chlorine (the chlorine cap).",
         ""]

# ---- Supplementary figures (numbered in order of first citation in the main text)
_LC = N["landfill_convention"][US]
_leg = (HERE / "supplementary_figures.md").read_text(encoding="utf-8")
_leg = _leg.replace("{LF_CREDIT_COUNTED}", f"{_LC['credit_x0_storage_counted_g_MJ']:.1f}".replace("-", "−")).replace(
    "{LF_CREDIT_NOT_COUNTED}", f"{_LC['credit_x0_storage_not_counted_g_MJ']:.0f}".replace("-", "−"))
SLEG = {int(m.group(1)): m.group(0) for m in re.finditer(r"(?m)^\*\*Supplementary Fig\. (\d+) \|.*$", _leg)}
SFILES = {1: "SFig1_system_and_limit", 2: "SFig2_target_probability", 3: "SFig3_landfill_sensitivity"}
SLEG = {k: v for k, v in SLEG.items() if k in SFILES}
assert sorted(SLEG) == sorted(SFILES)
# the heading starts a new page and stays with the first figure
parts += ["```{=openxml}", '<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:pageBreakBefore/></w:pPr><w:r><w:t>Supplementary Figures</w:t></w:r></w:p>',
          "```", ""]
for n in sorted(SFILES):
    if n > 1:
        parts += ["```{=openxml}", '<w:p><w:r><w:br w:type="page"/></w:r></w:p>', "```", ""]
    parts += [f"![]({ROOT / 'figures' / (SFILES[n] + '.png')}){{width=6.73in}}", "", SLEG[n], ""]
parts += ["```{=openxml}", '<w:p><w:r><w:br w:type="page"/></w:r></w:p>', "```", ""]

# ---- S1 rule text
parts += ["## Supplementary Table 1 | CORSIA rule text that sets the central reading",
          "",
          f"ICAO Document 07, *CORSIA Methodology for Calculating Actual Life Cycle Emissions Values*, November 2025 ({ref('icao_doc07')}). Quotations are verbatim.",
          "",
          "| Section | Text | How it is applied here |",
          "|---|---|---|",
          "| 2.2.1 System boundary | \"CO₂ emissions will not be considered if the CO₂ is produced from carbon of biogenic origin, or emanates from carbon that was either sourced directly from the atmosphere or from waste or residue gases of fossil origin which meet the conditions in Section 2.4.2.1.\" | Biogenic CO₂ vented or stored is not counted as an emission. |",
          "| 2.2.2 Carbon capture and sequestration | \"GHG emission reductions from geological carbon capture and sequestration (CCS) of CO₂ emissions otherwise occurring in the lifecycle stages of CEF production can be accounted for in the life cycle stages of the CEF supply chain.\" | Storage is credited only for CO₂ that would otherwise count, that is fossil CO₂. Storing biogenic CO₂ earns no credit (central case); the credited reading is reported as an alternative. |",
          "| 2.2.3 Assignment of emission burdens | \"Energy allocation will be used to assign emissions burdens to all co-products in proportion to their contribution to the total energy content (measured as lower heating value) of the products and co-products.\" | Allocation over all liquids and exported electricity. |",
          "| 2.4.1 Waste, residue and by-product feedstocks | \"Emissions generated during the collection, recovery, extraction, and processing of these wastes, residues, and by-products, however, will be included (life cycle stages 2-7, calculated as described in Section 2.2).\" | MSW collection and plastic collection and sorting are charged in every CORSIA calculation. |",
          "| 6.1, Equation 5 | \"LEC = [CH₄n × (GWP CH₄) − CO₂n − CO₂s − [avoided electricity credit]] / Y\" | Landfill emissions credit computed with the published Table 2 and Table 4 values, floored at zero; CO₂s counts the degradable organic carbon that does not decompose, DOC × (1 − DOCf) (Equation 3). |",
          ""]

# ---- S2 heating value
hv = pd.read_csv(R / "hv_check.csv")
ref_hv = N["hv_reference_MJ_kg"]
rows = []
vlab = {"central": "Central (EPA composition)", "inert": "Lowered with fines and grit", "wet": "Lowered with wetter food waste and fines"}
for _, r in hv.iterrows():
    rows.append({"Variant": vlab[r.variant], "Baseline": ARCH[r.archetype],
                 "HHV, combusted MSW as received (MJ/kg)": f"{r.HHV_ar_combusted:.1f}", "LHV, plant feed as received (MJ/kg)": f"{r.LHV_ar_plant_feed:.1f}",
                 "Jet (GJ per dry\u00a0t)": f"{r.jet_GJ_per_t_dry_feed:.2f}", "MFSP with capture (USD/GJ)": f"{r.MFSP_x0_capture:.1f}",
                 "Limit, US fate mix, 50%": pct(r["xstar|CI_us_mix|50%"]), "Limit, landfill, 50%": pct(r["xstar|CI_landfill|50%"]),
                 "Limit, CORSIA (central reading)": pct(r["xstar|corsia_actual_lec|CORSIA 10%"]),
                 "Limit, CORSIA (credited)": pct(r["xstar|corsia_actual_lec_biocredit|CORSIA 10%"])})
parts += ["## Supplementary Table 2 | Heating-value check",
          "",
          f"Reference higher heating values of US MSW as received: EPA GHGRP default {ref_hv['GHGRP_default_HHV']:.2f} MJ kg⁻¹ ({ref('ghgrp_c1')}); "
          f"EIA composite from EPA composition for 2005 {ref_hv['EIA2007_composite_2005_HHV']:.2f} MJ kg⁻¹ ({ref('eia2007')}); "
          f"US DOE range {ref_hv['DOE2019_range_HHV'][0]:.1f}–{ref_hv['DOE2019_range_HHV'][1]:.1f} MJ kg⁻¹ ({ref('doe2019')}). "
          "With capture; blending limit (Limit) in wt% of plant feed; MFSP at no added plastic.",
          "", md_table(pd.DataFrame(rows)), ""]

# ---- S3 scenarios
sc = pd.read_csv(R / "scenarios.csv")
sc = sc[sc.archetype.isin([US, US14]) & sc.method.isin(MLAB)]
piv = []
for (key, lab), g in sc.groupby(["scenario", "label"], sort=False):
    row = {"Scenario": lab.replace("CO2", "CO₂")}
    for m in MLAB:
        for a in (US, US14):
            r = g[(g.method == m) & (g.archetype == a)]
            row[f"{MLAB[m]} — {'EPA' if a == US else '¹⁴C'}"] = pct(r.x_star.iloc[0], r.status.iloc[0]) if len(r) else ""
    piv.append(row)
parts += ["## Supplementary Table 3 | Scenario results",
          "",
          "Blending limit (wt% of plant feed) with capture and the US resin mix, one setting changed from the central case. (Cl): chlorine cap binds; (–): MSW alone misses the target. "
          "Chlorine of non-plastic MSW, low and high: 0.24 and 0.83 wt% dry instead of 0.51. Storage of all undecomposed biogenic carbon: the landfill stores all biogenic carbon that does not decompose, "
          "not only the degradable organic carbon. Gasifier calibrated to a commercial plant: heat loss raised until the CO₂ share of the dry gas matches the commercial MSW gasifier of Figure 3a. "
          "CH₄ and tar slip: methane and tar after the reformer scale with the hydrocarbons in the raw gas, relative to MSW alone (rise with plastic) or to the biomass design case (above biomass design; Methods). "
          "FT chain-growth probability and methane selectivity: the ends of their sampled ranges. Every limit under each plant setting is in Supplementary Table 13.",
          "", md_table(pd.DataFrame(piv)), ""]

# ---- S4 landfill data
ld = pd.DataFrame(params.load("landfill_doc"))[["component", "DOC_dry", "DOCf", "lfg_category", "source", "status"]]
parts += ["## Supplementary Table 4 | Landfill decay data",
          "",
          f"Degradable organic carbon (DOC, kg C per kg dry waste) and fraction of DOC that decomposes (DOCf) by component, and the gas-collection category of Table 4 of the CORSIA methodology ({ref('icao_doc07')}). "
          "Where the tabulated DOC exceeds the biogenic carbon of the component as modelled (food, yard waste and, on the EPA baseline, textiles), the model caps DOC at that carbon. "
          "Stored carbon is DOC × (1 − DOCf).",
          "", md_table(ld.rename(columns={"component": "Component", "DOC_dry": "DOC (dry)", "lfg_category": "Collection category",
                                          "source": "Source", "status": "Status"})), ""]

# ---- S5 component properties
mc = pd.DataFrame(params.load("msw_components"))[["component", "C", "H", "O", "N", "S", "Cl", "ash", "moisture_ar", "biogenic_C_fraction", "status"]]
from wsaf import feedstock as _fs
_ocl = float(next(r for r in params.load("feed") if r["name"] == "msw.organic_Cl")["value"])
mc["Cl"] = [(_ocl if c in _fs.ORGANIC_CL else v) for c, v in zip(mc.component, mc.Cl)]
mc = mc.rename(columns={"component": "Component", "ash": "Ash", "moisture_ar": "Moisture (wt%, as received)",
                        "biogenic_C_fraction": "Biogenic share of C", "status": "Status"})
pm = pd.DataFrame(params.load("plastic_mix"))
parts += ["## Supplementary Table 5 | Waste component properties",
          "",
          f"Ultimate analysis (wt%, dry basis), as-received moisture (wt%) and biogenic share of carbon. The model renormalises each analysis to 100%. "
          f"Chlorine of food, paper, yard waste, wood, textiles, rubber and leather and nappies is the common value calibrated to US measurements ({_ocl:.2f} wt% dry; Methods, {ref('nbs1985')}); "
          "this value is derived, whatever the status of the rest of the row. "
          "Sources are listed in `data/parameters/msw_components.csv`.",
          "", md_table(mc), "",
          "US post-consumer resin mix (mass fractions) and properties:", "",
          md_table(pm[[c for c in pm.columns if c not in ("source", "verified", "note", None)]].rename(
              columns={"region": "Region", "ash_wt_pct_dry": "Ash (wt% dry)", "moisture_ar": "Moisture (wt%, as received)", "status": "Status"})), ""]

# ---- S6 compositions
arch = pd.DataFrame(params.load("msw_archetypes"))
from wsaf import feedstock as _fs
_c14 = {{v: k for k, v in _fs.C14_SWAP.items()}.get(k, k): v for k, v in _fs.archetype(US14).items()}
arch = pd.concat([arch, pd.DataFrame([{"archetype": US14, **{k: round(v, 1) for k, v in _c14.items()}}])], ignore_index=True)
keep = ["archetype", "food", "paper_cardboard", "yard_green", "wood", "textiles", "rubber_leather", "plastic", "glass", "metal", "misc_inorganic", "nappies", "other"]
parts += ["## Supplementary Table 6 | Waste compositions (wt%, as received)",
          "", md_table(arch[[c for c in keep if c in arch.columns]].assign(archetype=lambda d: d.archetype.map(lambda a: {**ARCH, "us_generation_2018": "US generation 2018 (EPA)", "us_combusted_2018": "US combusted 2018 (EPA)"}.get(a, a)))
                       .rename(columns={"archetype": "Composition", "paper_cardboard": "paper, cardboard", "yard_green": "yard",
                                        "rubber_leather": "rubber, leather", "misc_inorganic": "misc. inorganic"})), ""]

# ---- S7 uncertain inputs and Sobol
sob = pd.read_csv(R / "sobol.csv")
cases = [c for c in sob.case.unique() if "CI@" not in c]  # indices of CI at 20% plastic are in Supplementary Table 20
spec = uq.ranged()
CASE_LAB = lambda c: (c.replace("us_residual_2018_14C", "¹⁴C,").replace("us_residual_2018", "EPA,").replace("|CI_landfill|", " landfill, ")
                      .replace("|CI_us_mix|", " US fate mix, ").replace("|corsia_actual_lec|", " CORSIA, ").replace("CORSIA 10%", "10%"))
UNIT = {(f, r["name"]): r.get("unit", "") for f in ("process", "tea", "lca", "feed") for r in params.load(f)}
rows = []
for f, name, lo, mode, hi in spec:
    row = {"File": f, "Input": name, "Unit or meaning": UNIT.get((f, name), "") or "–", "Low": f"{lo:g}", "Mode": f"{mode:g}", "High": f"{hi:g}"}
    for c in cases:
        r = sob[(sob.case == c) & (sob.param == name) & (sob.file == f)]
        row[CASE_LAB(c)] = f"{r.ST.iloc[0]:.3f}" if len(r) else ""
    rows.append(row)
parts += ["## Supplementary Table 7 | Uncertain inputs and total-order Sobol indices",
          "",
          f"All {len(spec)} inputs with a range, sampled from triangular distributions (low, mode, high). Input names are those of the parameter files (Supplementary Table 8). "
          "A negative tipping fee is a fee received by the plant. "
          f"Columns at right give the total-order Sobol index of the blending limit for each case (Saltelli design, 1,024 base samples, {1024 * (len(spec) + 2):,} evaluations): "
          "EPA or ¹⁴C-anchored composition, accounting method and target.",
          "", md_table(pd.DataFrame(rows)), ""]

# ---- S8 assumptions
STAT = {"TRUE": "sourced", "ASSUMPTION": "assumption", "DERIVED": "derived"}
p8 = []
for f in ("process", "tea", "lca", "feed"):
    for r in params.load(f):
        rng = f"{r['low']}–{r['high']}" if str(r.get("low", "")).strip() not in ("", "None", "nan") else ""
        src = str(r.get("source", "")) + (f" ({r['note']})" if str(r.get("note", "")).strip() not in ("", "None", "nan") else "")
        p8.append({"File": f, "Parameter": r["name"], "Value": r["value"], "Range sampled": rng, "Unit or meaning": r.get("unit", "") or "–",
                   "Status": STAT.get(r.get("status", ""), r.get("status", "")), "Source, derivation or basis": src})
p8 = pd.DataFrame(p8)
parts += ["## Supplementary Table 8 | Model inputs and their sources", "",
          f"All {len(p8)} process, economic, life-cycle and feed inputs of the model, as held in `data/parameters/`. Status: sourced, taken from the "
          "source given; derived, computed from sourced data as stated; assumption, an engineering or economic value not taken from a single published "
          "source, with the sources that inform it. Inputs with a range are sampled in the Monte Carlo and Sobol analyses (triangular distributions with the "
          "value as mode); the others are fixed or run as scenarios. Waste component, landfill and composition data are in Supplementary Tables 4–6. "
          "Sources are cited as in the data files (author, year, table); the full references are in the main article, except for standards, "
          "price series and agency statistics used only here, which are identified by issuer, title and year.",
          "", md_table(p8), ""]

# ---- S9 model checks
V = pd.read_csv(R / "validation.csv")
V = V[["test", "quantity", "model", "reference", "unit", "source", "note"]].copy()
V["model"] = V.model.map(lambda v: f"{v:.4g}"); V["reference"] = V.reference.map(lambda v: f"{v:.4g}")
_chk = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_equations.py")], capture_output=True, text=True, check=True).stdout
_m = re.search(r"(\d+) checks, (\d+) failures \((\d+) blending limits", _chk)
VV = V[V.test.str.match(r"V[12] ")].copy()
VV = pd.concat([VV, pd.DataFrame([{"test": "V8 equations", "quantity": "independent re-coding of equations (1)–(22) against the model, all cases and plastic shares",
                                   "model": f"{int(_m.group(2))} failures", "reference": f"{int(_m.group(1)):,} comparisons", "unit": "-",
                                   "source": "scripts/check_equations.py",
                                   "note": f"relative tolerance 1e-6 (1e-9 for carbon intensities); includes {int(_m.group(3))} blending limits recomputed from the grid "
                                           "and checked against the root-finding solution"}])])
VA = V[~V.test.str.match(r"V[12] ")]
_ren = {"test": "Check", "quantity": "Quantity", "model": "Model", "reference": "Reference", "unit": "Unit", "source": "Reference source", "note": "Note"}
parts += ["## Supplementary Table 9 | Model checks: verification and validation",
          "", "a, Verification: the code solves the equations as written (closure, thermodynamic data and an independent re-coding of the "
          "equations). Computed by `scripts/validate.py` and `scripts/check_equations.py`.", "",
          md_table(VV.rename(columns=_ren)), "",
          "b, Validation: model predictions against independent data (Figure 3 and Methods). Computed by `scripts/validate.py`. Fuel yield and carbon "
          "recovery against published designs are compared in Supplementary Table 21.", "",
          md_table(VA.rename(columns=_ren)), ""]

# ---- S10 stream table of the process flow diagram (Fig. 10)
PS = json.load(open(R / "process_streams.json"))
SROWS = [("S1", "Residual MSW (as received)", "raw_msw", "t/h", 1), ("S2", "Metals and glass recovered", "recovered_metal_glass", "t/h", 1),
         ("S3", "MSW after recovery", "residual_msw", "t/h", 1), ("S4", "Separately collected plastic", "plastic", "t/h", 1),
         ("S5", "Blend to dryer (as received)", "blend_ar", "t/h", 1), ("S6", "Water evaporated in dryer", "dryer_water", "t/h", 1),
         ("S7", "Dried feed (10% moisture)", "dried_feed", "t/h", 1), ("S8", "Oxidant (95 mol% O₂, rest N₂ and Ar)", "oxidant", "t/h", 1),
         ("", "  of which O₂", "oxygen", "t/h", 1),
         ("S9", "Steam to gasifier", "steam", "t/h", 1), ("S10", "Raw syngas (wet)", "raw_syngas", "t/h", 1),
         ("S18", "Unconverted char and ash to boiler", "char_ash", "t/h", 1), ("", "  of which char", "char", "t/h", 2),
         ("", "Gasifier balance (S7 + S8 + S9 − S10 − S18)", "gasifier_balance_t_h", "t/h", 2),
         ("S11", "Quench and scrubber water (condensate with HCl and NH₃)", "ww_total", "t/h", 1),
         ("", "  of which HCl and NH₃ removed", "HCl_NH3", "t/h", 2), ("S19", "Steam to water–gas shift", "shift_steam", "t/h", 1),
         ("S20", "Shift knock-out water (unreacted steam) to treatment", "shift_condensate", "t/h", 1),
         ("", "H₂S to sulfur recovery", "h2s", "t/h", 2), ("", "Tar to boiler", "tar", "t/h", 2),
         ("S12", "CO₂ from acid-gas removal", "co2_agr", "t/h", 1),
         ("", "  biogenic share of S12", "co2_agr_bio_share", "%", 0), ("S13", "Clean syngas to FT", "clean_syngas", "t/h", 1),
         ("S14", "Jet fuel", "jet", "t/h", 2), ("", "  jet fuel energy (LHV)", "jet_MW", "MW", 0), ("S15", "Naphtha", "naphtha", "t/h", 2), ("S21", "FT reaction water to treatment", "ft_water", "t/h", 1),
         ("S22", "FT tail gas and refinery light ends to boiler (by mass balance)", "fuel_gas", "t/h", 1),
         ("S16", "Flue CO₂ (vented)", "flue_co2", "t/h", 1), ("S17", "Ash", "ash", "t/h", 1),
         ("", "Net power export", "net_power_MW", "MW", 1), ("", "Fossil share of feed carbon", "fossil_C_share_feed", "%", 0)]
for c in PS["cases"]:
    c["ww_total"] = c["condensate"] + c["HCl_NH3"]
rows = []
for sid, name, key, unit, dec in SROWS:
    vals = []
    for c in PS["cases"]:
        v = c[key] * (100 if unit == "%" else 1)
        v = 0.0 if abs(v) < 0.5 * 10 ** -dec else v
        vals.append("–" if (key == "plastic" and c["x"] == 0) else f"{v:,.{dec}f}")
    rows.append({"Stream": sid, "Description": name, "Unit": unit, "0 wt%": vals[0], "20 wt%": vals[1], "40 wt%": vals[2]})
parts += ["## Supplementary Table 10 | Stream table of the process flow diagram (Figure 1)",
          "", f"Plant of {PS['basis']['plant_dry_t_per_h']*24:,.0f} dry t d⁻¹ of feed; US residual MSW (EPA composition) with the US resin "
          "mix added at 0, 20 and 40 wt% of plant feed; CO₂ captured. Computed by `scripts/process_streams.py` from the plant model.",
          "", md_table(pd.DataFrame(rows)), ""]

from si_revision import revision_parts
parts += revision_parts(R, ROOT, ref, md_table)
md = "\n".join(parts)
md = re.sub(r"(?<=[\s(])-(?=\d)", "\u2212", md)  # true minus sign for negative numbers in the notes as well
if "--md-only" in sys.argv:
    # the tables and notes of the Supplementary Information as Markdown, without Word formatting
    (R / "si_tables.md").write_text(md.replace(str(ROOT) + "/", ""), encoding="utf-8")
    print("Supplementary Tables 1-24 and Note 1 written to results/si_tables.md")
    raise SystemExit(0)
(HERE / "_si.md").write_text(md, encoding="utf-8")
out = HERE / "P2_Supplementary_Information.docx"
subprocess.run(["pandoc", str(HERE / "_si.md"), "-f", "markdown", "-o", str(out)], check=True)
(HERE / "_si.md").unlink()
# landscape pages, Arial, 8-pt table text, black headings
import zipfile, shutil
work = HERE / "_si_docx"
if work.exists():
    shutil.rmtree(work)
with zipfile.ZipFile(out) as z:
    z.extractall(work)
d = (work / "word" / "document.xml").read_text(encoding="utf-8")
SECT = ('<w:sectPr><w:pgSz w:w="15840" w:h="12240" w:orient="landscape"/>'
        '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
d = re.sub(r"<w:sectPr\s*/>|<w:sectPr\b.*?</w:sectPr>", SECT, d, count=1, flags=re.S)


# tables span the text width (13,680 twips): scale pandoc's relative grid so that every renderer, not only Word, uses it
def _grid(m):
    cols = [int(v) for v in re.findall(r'w:w="(\d+)"', m.group(0))]
    tot = sum(cols) or 1
    return "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{round(c * 13680 / tot)}" />' for c in cols) + "</w:tblGrid>"


d = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", _grid, d, flags=re.S)


# pandoc caps images at 5.83 in; show each Supplementary Figure at its drawn size (171 mm = 6.73 in)
def _full_width(m):
    g = m.group(0)
    cx, cy = (int(v) for v in re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', g).groups())
    ncx = int(171 / 25.4 * 914400)
    ncy = round(cy * ncx / cx)
    return re.sub(r'(<wp:extent|<a:ext) cx="\d+" cy="\d+"', lambda k: f'{k.group(1)} cx="{ncx}" cy="{ncy}"', g)


d, nfw = re.subn(r"<w:drawing>.*?</w:drawing>", _full_width, d, flags=re.S)
if nfw != len(SFILES):
    raise SystemExit(f"figure width fix applied to {nfw} drawings, expected {len(SFILES)}")
(work / "word" / "document.xml").write_text(d, encoding="utf-8")
st = (work / "word" / "styles.xml").read_text(encoding="utf-8")
st = re.sub(r'<w:rFonts [^>]*/>', '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial"/>', st)
st = re.sub(r'<w:color [^>]*w:themeColor="accent\d"[^>]*/>', '<w:color w:val="000000" />', st)
st = re.sub(r'(<w:color [^>]*/>)&gt;', r'\1', st)
st = re.sub(r'(<w:style w:styleId="Compact" w:type="paragraph">.*?)(</w:style>)',
            lambda m: m.group(1) + '<w:rPr><w:sz w:val="15"/><w:szCs w:val="15"/></w:rPr>' + m.group(2), st, count=1, flags=re.S)
(work / "word" / "styles.xml").write_text(st, encoding="utf-8")
out.unlink()
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for pth in sorted(work.rglob("*")):
        if pth.is_file():
            z.write(pth, pth.relative_to(work).as_posix())
shutil.rmtree(work)
print(out.name, len(md) // 1000, "kB of text")
