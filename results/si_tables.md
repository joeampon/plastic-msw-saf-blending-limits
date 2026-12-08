# Supplementary Information

**Plastic blending limits for sustainable aviation fuel from municipal solid waste**

Joseph Amponsah^1^, Pallavi Dubey^1^, Jian Shi^2^, Mark Mba Wright^1\*^

^1^ Department of Mechanical Engineering, Iowa State University, Ames, IA, USA. ^2^ Department of Biosystems and Agricultural Engineering, University of Kentucky, Lexington, KY, USA.

\*Corresponding author: markmw@iastate.edu

Reference numbers refer to the reference list of the main article. Every value in these tables is read from the model's parameter and result files by `scripts/si/build_si.py`. The blending limit is the largest share of added plastic (wt% of plant feed as received) at which the fuel still meets a target, with every smaller share also meeting it and the dry feed at or below 1 wt% chlorine (the chlorine cap).

```{=openxml}
<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:pageBreakBefore/></w:pPr><w:r><w:t>Supplementary Figures</w:t></w:r></w:p>
```

![](figures/SFig1_system_and_limit.png){width=6.73in}

**Supplementary Fig. 1 | How the blending limit is defined.** **a**, Jet carbon intensity (US fate mix, EPA baseline) against plastic share without and with capture; the band is the 5th–95th percentile range of 2,000 Monte Carlo draws with capture, and the grey area lies below the target; the thin black line is fossil jet (89 g CO₂e MJ⁻¹). The blending limit is the largest plastic share at which the line stays at or below the target (here 50% below 89 g CO₂e MJ⁻¹), with the feed at or below 1 wt% chlorine. Here the chlorine cap binds first (filled marker, on the curve); the target alone would allow the share marked by the open circle. **b**, Fate of feed carbon (EPA baseline, no capture) for MSW alone and with 20 and 40 wt% added plastic, split into fossil and biogenic carbon; the right-hand column gives the fossil share of feed carbon. The 40 wt% case (*) lies above the 1 wt% chlorine cap and is shown for comparison only.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

![](figures/SFig2_target_probability.png){width=6.73in}

**Supplementary Fig. 2 | Probability of meeting each target.** Share of 2,000 Monte Carlo draws in which the fuel meets the target and the feed meets the chlorine cap, with capture, for the EPA (top) and ¹⁴C-anchored (bottom) baselines. **a,d**, physical accounting with the waste otherwise landfilled and **b,e**, with the US fate mix, one line for each target; **c,f**, the CORSIA threshold (80.1 g CO₂e MJ⁻¹) applied to the actual value minus the landfill credit, under the central reading (solid) and if stored biogenic CO₂ were credited (dashed). The grey dashed line marks 90% of draws.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

![](figures/SFig3_landfill_sensitivity.png){width=6.73in}

**Supplementary Fig. 3 | Sensitivity of the landfill result.** Blending limit for 50% below 89, waste otherwise landfilled, with capture, US resin mix, under alternative landfill settings: IPCC bulk decay; minimal or active gas collection (ICAO Document 07 Table 4, temperate wet climate); landfill carbon storage not counted; all undecomposed biogenic carbon counted as stored; no power from landfill gas; and an unmanaged dumpsite. Cl: the chlorine cap binds. With landfill carbon storage not counted, the landfill credit for US residual MSW alone (EPA baseline) grows from −13.9 to −67 g CO₂e MJ⁻¹.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

## Supplementary Table 1 | CORSIA rule text that sets the central reading

ICAO Document 07, *CORSIA Methodology for Calculating Actual Life Cycle Emissions Values*, November 2025 (ref. 6). Quotations are verbatim.

| Section | Text | How it is applied here |
|---|---|---|
| 2.2.1 System boundary | "CO₂ emissions will not be considered if the CO₂ is produced from carbon of biogenic origin, or emanates from carbon that was either sourced directly from the atmosphere or from waste or residue gases of fossil origin which meet the conditions in Section 2.4.2.1." | Biogenic CO₂ vented or stored is not counted as an emission. |
| 2.2.2 Carbon capture and sequestration | "GHG emission reductions from geological carbon capture and sequestration (CCS) of CO₂ emissions otherwise occurring in the lifecycle stages of CEF production can be accounted for in the life cycle stages of the CEF supply chain." | Storage is credited only for CO₂ that would otherwise count, that is fossil CO₂. Storing biogenic CO₂ earns no credit (central case); the credited reading is reported as an alternative. |
| 2.2.3 Assignment of emission burdens | "Energy allocation will be used to assign emissions burdens to all co-products in proportion to their contribution to the total energy content (measured as lower heating value) of the products and co-products." | Allocation over all liquids and exported electricity. |
| 2.4.1 Waste, residue and by-product feedstocks | "Emissions generated during the collection, recovery, extraction, and processing of these wastes, residues, and by-products, however, will be included (life cycle stages 2-7, calculated as described in Section 2.2)." | MSW collection and plastic collection and sorting are charged in every CORSIA calculation. |
| 6.1, Equation 5 | "LEC = [CH₄n × (GWP CH₄) − CO₂n − CO₂s − [avoided electricity credit]] / Y" | Landfill emissions credit computed with the published Table 2 and Table 4 values, floored at zero; CO₂s counts the degradable organic carbon that does not decompose, DOC × (1 − DOCf) (Equation 3). |

## Supplementary Table 2 | Heating-value check

Reference higher heating values of US MSW as received: EPA GHGRP default 11.57 MJ kg⁻¹ (ref. 63); EIA composite from EPA composition for 2005 13.64 MJ kg⁻¹ (ref. 64); US DOE range 11.6–15.1 MJ kg⁻¹ (ref. 65). With capture; blending limit (Limit) in wt% of plant feed; MFSP at no added plastic.

| Variant | Baseline | HHV, combusted MSW as received (MJ kg⁻¹) | LHV, plant feed as received (MJ kg⁻¹) | Jet (GJ per dry t) | MFSP with capture (USD GJ⁻¹) | Limit, US fate mix, 50% | Limit, landfill, 50% | Limit, CORSIA (central reading) | Limit, CORSIA (credited) |
|-----------------------------------|------------------------------|---------------------------------|------------------------------|----------------|---------------------------|------------------------|---------------------------------|------------------------------|------------------------------------|
| Central (EPA composition) | US residual (EPA) | 15.2 | 15.4 | 6.06 | 34.5 | 27.2 | 17.8 | 5.9 | 27.2 |
| Central (EPA composition) | US residual (¹⁴C) | 15.2 | 14.5 | 5.79 | 34.8 | 30.1 | 26.7 | 16.1 | 30.1 |
| Lowered with fines and grit | US residual (EPA) | 11.6 | 11.2 | 3.89 | 50.0 | 27.3 | 15.0 | 2.2 | 24.0 |
| Lowered with fines and grit | US residual (¹⁴C) | 11.6 | 10.5 | 3.61 | 52.2 | 33.8 | 22.3 | 10.7 | 31.4 |
| Lowered with wetter food waste and fines | US residual (EPA) | 11.6 | 11.2 | 4.02 | 48.6 | 23.1 | 10.5 | 0.0 | 21.7 |
| Lowered with wetter food waste and fines | US residual (¹⁴C) | 11.6 | 10.2 | 3.66 | 51.3 | 30.8 | 19.2 | 9.6 | 30.4 |

## Supplementary Table 3 | Scenario results

Blending limit (wt% of plant feed) with capture and the US resin mix, one setting changed from the central case. (Cl): chlorine cap binds; (–): MSW alone misses the target. Chlorine of non-plastic MSW, low and high: 0.24 and 0.83 wt% dry instead of 0.51. Storage of all undecomposed biogenic carbon: the landfill stores all biogenic carbon that does not decompose, not only the degradable organic carbon. Gasifier calibrated to a commercial plant: heat loss raised until the CO₂ share of the dry gas matches the commercial MSW gasifier of Figure 3a. CH₄ and tar slip: methane and tar after the reformer scale with the hydrocarbons in the raw gas, relative to MSW alone (rise with plastic) or to the biomass design case (above biomass design; Methods). FT chain-growth probability and methane selectivity: the ends of their sampled ranges. Every limit under each plant setting is in Supplementary Table 13.

| Scenario | Physical, US fate mix, 50% below 89 — EPA | Physical, US fate mix, 50% below 89 — ¹⁴C | Physical, otherwise landfilled, 50% below 89 — EPA | Physical, otherwise landfilled, 50% below 89 — ¹⁴C | CORSIA actual value, 10% below 89 (central reading) — EPA | CORSIA actual value, 10% below 89 (central reading) — ¹⁴C |
|-----------------------------------|---------------------------------|---------------------------------|---------------------------------------|---------------------------------------|------------------------------|------------------------------|
| Central case | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.7 | 5.9 | 16.1 |
| Clean grid (0.10 kg CO₂e kWh⁻¹) | 27.2 (Cl) | 30.1 (Cl) | 13.4 | 22.3 | 10.0 | 19.8 |
| Coal-heavy grid (0.70 kg CO₂e kWh⁻¹) | 27.2 (Cl) | 30.1 (Cl) | 23.6 | 30.1 (Cl) | 4.2 | 15.4 |
| Chlorine cap 0.6 wt% | 0.0 (Cl) | 0.0 (Cl) | 0.0 (Cl) | 0.0 (Cl) | 0.0 (Cl) | 0.0 (Cl) |
| Chlorine cap 1.5 wt% | 31.9 | 39.3 | 17.8 | 26.7 | 5.9 | 16.1 |
| Landfill: minimal gas collection | 27.2 (Cl) | 30.1 (Cl) | 27.1 | 30.1 (Cl) | 21.2 | 29.9 |
| Landfill: active gas collection | 18.6 | 27.7 | 2.6 | 13.4 | 4.2 | 15.4 |
| Landfill: IPCC bulk decay (DOC~f~ 0.5) | 27.2 (Cl) | 30.1 (Cl) | 21.1 | 29.8 | 5.9 | 16.1 |
| Landfill carbon storage not counted | 27.2 (Cl) | 30.1 (Cl) | 27.2 (Cl) | 30.1 (Cl) | 5.9 | 16.1 |
| Landfill: all undecomposed biogenic carbon counted as stored | 27.2 (Cl) | 30.1 (Cl) | 14.0 | 20.4 | 5.9 | 16.1 |
| No power from landfill gas | 27.2 (Cl) | 30.1 (Cl) | 20.6 | 29.2 | 11.3 | 20.9 |
| Unmanaged dumpsite (MCF 0.8, no gas capture) | 27.2 (Cl) | 30.1 (Cl) | 27.2 (Cl) | 30.1 (Cl) | 27.2 (Cl) | 30.1 (Cl) |
| WGS approach −100 K | 27.2 (Cl) | 30.1 (Cl) | 17.9 | 26.8 | 6.0 | 16.2 |
| WGS approach +100 K | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.7 | 5.8 | 16.0 |
| Refinery: de Klerk Table 22 design | 27.2 (Cl) | 30.1 (Cl) | 17.2 | 26.1 | 0.7 | 11.1 |
| Refinery keeps 12% diesel | 27.2 (Cl) | 30.1 (Cl) | 18.0 | 26.9 | 7.1 | 17.3 |
| AGR removes 90% of CO₂ | 27.2 (Cl) | 30.1 (Cl) | 15.2 | 24.3 | 3.2 | 13.7 |
| CH₄ and tar slip rise with plastic | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.7 | 5.8 | 15.7 |
| CH₄ and tar slip above biomass design | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.7 | 2.8 | 13.3 |
| FT chain-growth probability 0.85 | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.8 | 5.9 | 16.1 |
| FT methane selectivity 12% | 27.2 (Cl) | 30.1 (Cl) | 17.6 | 26.5 | 4.3 | 14.6 |
| FT CO conversion 60% | 27.2 (Cl) | 30.1 (Cl) | 17.1 | 26.1 | 0.0 (–) | 8.5 |
| FT CO conversion 85% | 27.2 (Cl) | 30.1 (Cl) | 18.8 | 27.7 | 21.6 | 30.1 (Cl) |
| CORSIA: stored biogenic CO₂ credited | 27.2 (Cl) | 30.1 (Cl) | 17.8 | 26.7 | 27.2 (Cl) | 30.1 (Cl) |
| Chlorine of non-plastic MSW 0.24 wt% (30% of MSW chlorine) | 32.0 | 39.4 | 17.9 | 26.8 | 6.0 | 16.2 |
| Chlorine of non-plastic MSW 0.83 wt% (60% of MSW chlorine) | 8.0 (Cl) | 11.8 (Cl) | 8.0 (Cl) | 11.8 (Cl) | 5.8 | 11.8 (Cl) |
| Gasifier calibrated to the commercial MSW gasifier (heat loss raised to match its CO₂ share) | 27.2 (Cl) | 30.1 (Cl) | 21.3 | 30.0 | 0.4 | 10.8 |
| MSW heating value at GHGRP default (more fines) | 27.3 | 33.8 | 15.0 | 22.3 | 2.2 | 10.7 |
| MSW heating value at GHGRP default (wetter, more fines) | 23.1 | 30.8 | 10.5 | 19.2 | 0.0 (–) | 9.6 |

## Supplementary Table 4 | Landfill decay data

Degradable organic carbon (DOC, kg C per kg dry waste) and fraction of DOC that decomposes (DOCf) by component, and the gas-collection category of Table 4 of the CORSIA methodology (ref. 6). Where the tabulated DOC exceeds the biogenic carbon of the component as modelled (food, yard waste and, on the EPA baseline, textiles), the model caps DOC at that carbon. Stored carbon is DOC × (1 − DOCf).

| Component | DOC (dry) | DOC~f~ | Collection category | Source | Status |
|------------------------------------------|---------------------|------------------------|-------------------------------------------------|----------------------------------------|------------------------------|
| paper_cardboard | 0.405 | 0.4375 | Paper/textiles | ICAO Doc 07 (Nov 2025) Table 2 (from US EPA WARM): equal-weight mean of corrugated containers (0.47/0.45), newspaper (0.49/0.16), office paper (0.32/0.88) and coated paper (0.34/0.26) | derived |
| food | 0.50 | 0.84 | Food waste/sewage sludge | ICAO Doc 07 Table 2 food waste | sourced |
| yard_green | 0.4667 | 0.28 | Other organic putrescible/garden | ICAO Doc 07 Table 2: equal-weight mean of grass (0.45/0.46), leaves (0.46/0.15) and branches (0.49/0.23) | derived |
| wood | 0.4633 | 0.11 | Wood/straw | ICAO Doc 07 Table 2: equal-weight mean of dimensional lumber (0.49/0.12), medium-density fibreboard (0.44/0.16) and wood flooring (0.46/0.05) | derived |
| textiles | 0.30 | 0.4375 | Paper/textiles | DOC: IPCC 2006 Vol. 5 Table 2.4 textiles (24% of wet waste at 80% dry matter = 0.30 dry); DOC~f~: paper mean (no textile value in Doc 07 Table 2) | assumption |
| textiles_14C | 0.30 | 0.4375 | Paper/textiles | as textiles | assumption |
| nappies | 0.60 | 0.50 | Paper/textiles | IPCC 2006 Vol. 5 Table 2.4 disposable nappies: DOC 24% of wet waste at 40% dry matter = 0.60 dry; DOC~f~: IPCC default 0.5 | derived |

## Supplementary Table 5 | Waste component properties

Ultimate analysis (wt%, dry basis), as-received moisture (wt%) and biogenic share of carbon. The model renormalises each analysis to 100%. Chlorine of food, paper, yard waste, wood, textiles, rubber and leather and nappies is the common value calibrated to US measurements (0.51 wt% dry; Methods, ref. 39); this value is derived, whatever the status of the rest of the row. Sources are listed in `data/parameters/msw_components.csv`.

| Component | C | H | O | N | S | Cl | Ash | Moisture (wt%, as received) | Biogenic share of C | Status |
|-------------------------------------------------|------------------|----------------|------------------|----------------|----------------|----------------|------------------|---------------------------------|------------------------------|------------------------|
| food | 48.0 | 6.4 | 37.6 | 2.6 | 0.4 | 0.51 | 5.0 | 70.0 | 1.0 | sourced |
| paper_cardboard | 44.7 | 6.04 | 42.59 | 0.2 | 0.1 | 0.51 | 7.26 | 6.0 | 1.0 | sourced |
| yard_green | 43.2 | 6.93 | 38.3 | 1.04 | 0.0 | 0.51 | 8.8 | 60.0 | 1.0 | sourced |
| wood | 49.56 | 5.9 | 39.58 | 1.19 | 0.07 | 0.51 | 3.71 | 15.0 | 1.0 | sourced |
| textiles | 56.59 | 5.29 | 34.68 | 1.39 | 0.03 | 0.51 | 2.0 | 10.0 | 0.24 | derived |
| rubber_leather | 70.9 | 7.58 | 8.34 | 2.8 | 1.72 | 0.51 | 10.5 | 6.0 | 0.3 | derived |
| glass | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 2.0 | 1.0 | sourced |
| metal | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 3.0 | 1.0 | sourced |
| other | 3.0 | 0.4 | 1.5 | 0.1 | 0.1 | 0.0 | 94.9 | 10.0 | 0.0 | sourced |
| misc_inorganic | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 2.0 | 1.0 | sourced |
| textiles_14C | 56.59 | 5.29 | 34.68 | 1.39 | 0.03 | 0.51 | 2.0 | 10.0 | 0.55 | derived |
| rubber_leather_14C | 70.9 | 7.58 | 8.34 | 2.8 | 1.72 | 0.51 | 10.5 | 6.0 | 0.80 | sourced |
| nappies | 70.0 | 6.0 | 22.0 | 0.5 | 0.0 | 0.51 | 1.5 | 60.0 | 0.9 | derived |

US post-consumer resin mix (mass fractions) and properties:

| Region | PE | PP | PS | PET | PVC | Ash (wt% dry) | Moisture (wt%, as received) | Status |
|--------------------------------------------|--------------------|--------------------|--------------------|--------------------|--------------------|------------------|---------------------------------|------------------------|
| us_residual_2018 | 0.4740 | 0.2750 | 0.0761 | 0.1463 | 0.0285 | 7.6 | 2.0 | derived |

## Supplementary Table 6 | Waste compositions (wt%, as received)

| Composition | food | paper, cardboard | yard | wood | textiles | rubber, leather | plastic | glass | metal | misc. inorganic | nappies | other |
|---------------------------------------|------------------|---------------------------------|------------------|------------------|------------------------------|---------------------------|---------------------------|---------------------|---------------------|---------------------------------|---------------------------|---------------------|
| US residual (EPA) | 24.1 | 11.8 | 7.2 | 8.3 | 7.7 | 3.4 | 18.5 | 5.2 | 9.5 | 2.3 | 0.0 | 2.0 |
| US generation 2018 (EPA) | 21.6 | 23.1 | 12.1 | 6.2 | 5.8 | 3.1 | 12.2 | 4.2 | 8.8 | 1.4 | 0.0 | 1.5 |
| US combusted 2018 (EPA) | 21.9 | 12.2 | 7.4 | 8.2 | 9.3 | 7.2 | 16.3 | 4.8 | 8.5 | 2.3 | 0.0 | 1.9 |
| High income | 30.5 | 18.5 | 4.0 | 2.2 | 3.3 | 0.3 | 14.4 | 5.7 | 5.3 | 0.0 | 1.8 | 13.9 |
| Upper-middle income | 43.3 | 11.5 | 3.2 | 0.9 | 2.5 | 0.3 | 13.6 | 4.4 | 4.0 | 0.0 | 2.8 | 13.6 |
| Lower-middle income | 49.2 | 8.9 | 2.1 | 1.3 | 2.6 | 0.6 | 11.3 | 3.6 | 4.1 | 0.0 | 1.8 | 14.5 |
| Low income | 53.5 | 6.8 | 0.8 | 0.5 | 3.3 | 0.1 | 7.3 | 3.2 | 2.7 | 0.0 | 0.5 | 21.2 |
| US residual (¹⁴C) | 25.0 | 12.2 | 7.5 | 8.6 | 8.0 | 3.5 | 15.5 | 5.4 | 9.8 | 2.4 | 0.0 | 2.1 |

## Supplementary Table 7 | Uncertain inputs and total-order Sobol indices

All 84 inputs with a range, sampled from triangular distributions (low, mode, high). Input names are those of the parameter files (Supplementary Table 8). A negative tipping fee is a fee received by the plant. Columns at right give the total-order Sobol index of the blending limit for each case (Saltelli design, 1,024 base samples, 88,064 evaluations): EPA or ¹⁴C-anchored composition, accounting method and target.

| File | Input | Unit or meaning | Low | Mode | High | EPA, landfill, 50% | EPA, US fate mix, 50% | ¹⁴C, US fate mix, 50% | ¹⁴C, CORSIA, 10% |
|-----------------------|-----------------------------------------------------------|--------------------------------------------------------|-----------------------|-----------------------|-----------------------|---------------------------------|------------------|------------------|---------------------------|
| process | moisture_after_dryer | kg kg⁻¹ wet | 0.08 | 0.1 | 0.15 | 0.001 | 0.000 | 0.000 | 0.000 |
| process | T_gasifier_out | K | 1143.15 | 1173.15 | 1223.15 | 0.001 | 0.001 | 0.000 | 0.000 |
| process | wgs_approach | K | −50 | 0 | 50 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | steam_to_dry_feed | kg kg⁻¹ dry | 0.1 | 0.17 | 0.3 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | min_steam_to_C | mol H₂O (steam + feed moisture) per mol feed C | 0.3 | 0.4 | 0.6 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | T_steam | K | 523.15 | 573.15 | 673.15 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | O2_purity | mol mol⁻¹ | 0.9 | 0.95 | 0.995 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | heat_loss_frac | of dry feed LHV | 0.01 | 0.02 | 0.04 | 0.000 | 0.000 | 0.000 | 0.002 |
| process | char_C_frac_bio | of biogenic C | 0.02 | 0.05 | 0.1 | 0.002 | 0.001 | 0.001 | 0.005 |
| process | char_C_frac_fossil | of fossil C | 0 | 0.01 | 0.03 | 0.001 | 0.001 | 0.000 | 0.009 |
| process | ch4_C_frac | of gas C after reformer | 0.01 | 0.02 | 0.05 | 0.000 | 0.000 | 0.000 | 0.029 |
| process | tar_C_frac | of gas C after reformer | 0.0005 | 0.002 | 0.005 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | hc_C_frac_raw_bio | of gas C at gasifier exit (CH₄+C2+tar) | 0.1 | 0.16 | 0.25 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | hc_C_frac_raw_fossil | of gas C at gasifier exit (CH₄+CnHm+BTX) | 0.4 | 0.52 | 0.6 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | N_to_NH3 | mol mol⁻¹ fuel N | 0.2 | 0.5 | 0.8 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | P_gasifier | bar | 1.1 | 1.5 | 3 | 0.005 | 0.004 | 0.002 | 0.002 |
| process | P_FT | bar | 20 | 25 | 30 | 0.001 | 0.001 | 0.000 | 0.000 |
| process | compressor_eff | isothermal-equivalent | 0.7 | 0.75 | 0.8 | 0.001 | 0.000 | 0.000 | 0.000 |
| process | H2_CO_target | mol mol⁻¹ | 2 | 2.05 | 2.1 | 0.003 | 0.002 | 0.001 | 0.000 |
| process | agr_CO2_removal | frac | 0.9 | 0.95 | 0.99 | 0.021 | 0.015 | 0.006 | 0.032 |
| process | ft_CO_conv | overall with recycle | 0.6 | 0.7 | 0.85 | 0.003 | 0.002 | 0.001 | 0.631 |
| process | ft_H2_conv_max | frac | 0.9 | 0.95 | 0.98 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | ft_alpha | ASF | 0.85 | 0.9 | 0.92 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | ft_CH4_sel | C-basis | 0.04 | 0.07 | 0.12 | 0.000 | 0.000 | 0.000 | 0.001 |
| process | boiler_eff | LHV | 0.85 | 0.88 | 0.9 | 0.001 | 0.001 | 0.000 | 0.000 |
| process | eta_HP | power/heat | 0.3 | 0.33 | 0.38 | 0.028 | 0.021 | 0.008 | 0.013 |
| process | eta_MP | power/heat | 0.15 | 0.2 | 0.25 | 0.004 | 0.003 | 0.001 | 0.002 |
| process | eta_LP_penalty | power/heat | 0.1 | 0.15 | 0.2 | 0.003 | 0.002 | 0.001 | 0.001 |
| process | T_syngas_cooled | K | 453.15 | 473.15 | 523.15 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | dry_heat_per_kg_water | MJ kg⁻¹ evaporated | 2.8 | 3 | 3.5 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | asu_kwh_per_kg_O2 | kWh kg⁻¹ | 0.22 | 0.27 | 0.38 | 0.006 | 0.005 | 0.002 | 0.003 |
| process | agr_kwh_per_kg_CO2 | kWh kg⁻¹ | 0.03 | 0.06 | 0.15 | 0.007 | 0.005 | 0.002 | 0.003 |
| process | co2_comp_kwh_per_kg | kWh kg⁻¹ CO₂ to 110 bar | 0.09 | 0.11 | 0.13 | 0.001 | 0.001 | 0.000 | 0.000 |
| process | shred_kwh_per_t | kWh t⁻¹ wet | 14 | 20 | 30 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | bop_frac | of gross power | 0.02 | 0.03 | 0.05 | 0.001 | 0.001 | 0.000 | 0.000 |
| process | mrf_recovery_metal | frac | 0.85 | 0.9 | 0.95 | 0.000 | 0.001 | 0.001 | 0.000 |
| process | mrf_recovery_glass | frac | 0.7 | 0.85 | 0.95 | 0.001 | 0.002 | 0.002 | 0.000 |
| process | ref_jet | mass frac of total LTFT product (excl. H₂, CO, CO₂, H₂O) | 0.57 | 0.627 | 0.627 | 0.000 | 0.000 | 0.000 | 0.001 |
| process | ref_gasoline | mass frac of total LTFT product | 0.196 | 0.218 | 0.218 | 0.000 | 0.000 | 0.000 | 0.000 |
| process | ref_diesel | mass frac of total LTFT product | 0 | 0 | 0.12 | 0.000 | 0.000 | 0.000 | 0.004 |
| process | ref_lpg_fuelgas | mass frac of total LTFT product | 0.114 | 0.114 | 0.188 | 0.000 | 0.000 | 0.000 | 0.034 |
| lca | grid_EF | kg CO₂e kWh⁻¹ | 0.33 | 0.397 | 0.45 | 0.004 | 0.001 | 0.000 | 0.003 |
| lca | msw_collection | kg CO₂e t⁻¹ wet MSW | 10 | 20 | 40 | 0.000 | 0.000 | 0.000 | 0.026 |
| lca | mpw_collection_sorting | kg CO₂e t⁻¹ wet plastic | 30 | 60 | 120 | 0.002 | 0.003 | 0.001 | 0.005 |
| lca | chemicals_catalysts | g CO₂e MJ⁻¹ liquids | 0.5 | 1.5 | 3 | 0.002 | 0.002 | 0.001 | 0.007 |
| lca | fuel_td | g CO₂e MJ⁻¹ | 0.5 | 1 | 1.5 | 0.000 | 0.000 | 0.000 | 0.002 |
| lca | ccs_transport_storage | kg CO₂e t⁻¹ CO₂ | 1 | 2.5 | 10 | 0.000 | 0.000 | 0.000 | 0.001 |
| lca | ash_landfill | kg CO₂e t⁻¹ ash | 2 | 5 | 10 | 0.000 | 0.000 | 0.000 | 0.000 |
| lca | wte_net_elec_eff | LHV basis | 0.14 | 0.16 | 0.22 | 0.000 | 0.006 | 0.002 | 0.000 |
| lca | wte_bottom_ash_C | frac of C unburned | 0 | 0.01 | 0.03 | 0.000 | 0.000 | 0.000 | 0.000 |
| lca | lf_operation | kg CO₂e t⁻¹ wet waste landfilled | 2 | 5 | 10 | 0.001 | 0.000 | 0.000 | 0.000 |
| lca | lf_capture | scale on Doc 07 Table 4 collection efficiencies | 0.85 | 1 | 1.15 | 0.244 | 0.069 | 0.024 | 0.000 |
| lca | lf_docf_scale | scale on material DOC~f~ | 0.75 | 1 | 1.25 | 0.409 | 0.114 | 0.036 | 0.000 |
| tea | online_frac | – | 0.85 | 0.9 | 0.92 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | reformer_share_A400 | of A400 | 0.17 | 0.3 | 0.4 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | cap_mrf | MUSD2015 @ 2500 t d⁻¹ feedstock | 45 | 90 | 135 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | cap_co2_compression | MUSD2023 @ 2000 t d⁻¹ CO₂ | 15 | 25 | 40 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | cap_chlorine | MUSD2023 @ 10 t d⁻¹ HCl | 2 | 4 | 8 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | scale_exp | – | 0.6 | 0.7 | 0.8 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | contingency | of TDIC | 0.1 | 0.2 | 0.3 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | loan_rate | – | 0.06 | 0.08 | 0.1 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | tipping_fee | USD t⁻¹ raw MSW (metric) | −93.1 | −62.6 | −47.6 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | plastic_price | USD t⁻¹ wet plastic | −50 | 20 | 100 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | metal_credit | USD t⁻¹ recovered metal | 150 | 300 | 500 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | ash_disposal | USD t⁻¹ ash | 20 | 40 | 60 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | naoh_price | USD kg⁻¹ | 0.35 | 0.5 | 0.7 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | other_varopex | USD GJ⁻¹ liquids | 0.3 | 0.5 | 1 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | elec_price_export | USD kWh⁻¹ | 0.03 | 0.04 | 0.08 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | diesel_price | USD GJ⁻¹ | 17.3 | 20 | 21.2 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | naphtha_price | USD GJ⁻¹ | 14 | 17 | 21 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | labor | MUSD2024 yr⁻¹ | 3 | 4 | 8 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | ccs_ts_cost | USD t⁻¹ CO₂ | 10 | 10 | 16.5 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | mrf_opex | USD t⁻¹ raw MSW | 20 | 30 | 45 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | elec_price_import | USD kWh⁻¹ | 0.07 | 0.081 | 0.11 | 0.000 | 0.000 | 0.000 | 0.000 |
| tea | fossil_jet_price | USD GJ⁻¹ | 17.8 | 20.6 | 20.6 | 0.000 | 0.000 | 0.000 | 0.000 |
| feed | textiles.bio_C | biogenic share of textile carbon (EPA baseline) | 0.18 | 0.24 | 0.4 | 0.005 | 0.002 | 0.000 | 0.000 |
| feed | textiles_14C.bio_C | biogenic share of textile carbon (¹⁴C baseline) | 0.45 | 0.55 | 0.65 | 0.000 | 0.000 | 0.005 | 0.001 |
| feed | rubber_leather.bio_C | biogenic share of rubber/leather carbon (EPA baseline) | 0.15 | 0.3 | 0.45 | 0.003 | 0.001 | 0.000 | 0.000 |
| feed | plastic.moisture_ar | wt% as received | 1 | 2 | 5 | 0.001 | 0.002 | 0.001 | 0.000 |
| feed | plastic.ash | wt% dry | 2 | 7.6 | 12 | 0.025 | 0.084 | 0.073 | 0.006 |
| feed | food.moisture_ar | wt% as received | 60 | 70 | 78 | 0.132 | 0.044 | 0.009 | 0.169 |
| feed | msw.plastic_factor | scale on the plastic share of the MSW composition | 0.8 | 1 | 1.2 | 0.052 | 0.048 | 0.000 | 0.000 |
| feed | msw.food_factor | scale on the food share of the MSW composition | 0.85 | 1 | 1.15 | 0.018 | 0.005 | 0.002 | 0.028 |
| feed | msw.organic_Cl | wt% dry (chlorine of non-plastic combustible MSW components) | 0.24 | 0.51 | 0.83 | 0.136 | 0.720 | 0.893 | 0.035 |

## Supplementary Table 8 | Model inputs and their sources

All 128 process, economic, life-cycle and feed inputs of the model, as held in `data/parameters/`. Status: sourced, taken from the source given; derived, computed from sourced data as stated; assumption, an engineering or economic value not taken from a single published source, with the sources that inform it. Inputs with a range are sampled in the Monte Carlo and Sobol analyses (triangular distributions with the value as mode); the others are fixed or run as scenarios. Waste component, landfill and composition data are in Supplementary Tables 4–6. Sources are cited as in the data files (author, year, table); the full references are in the main article, except for standards, price series and agency statistics used only here, which are identified by issuer, title and year.

| File | Parameter | Value | Range sampled | Unit or meaning | Status | Source, derivation or basis |
|-----------------------|------------------------------------------------------------------|-----------------------|------------------------------------------|-------------------------------------------------------------|------------------------------|-----------------------------------------------------------------------------------|
| process | moisture_after_dryer | 0.10 | 0.08–0.15 | kg kg⁻¹ wet | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) p.19-23 (dried to 10% moisture) |
| process | T_gasifier_out | 1173.15 | 1143.15–1223.15 | K | assumption | design choice for the gasifier + autothermal reformer block outlet, within reported practice: Swanson et al. 2010 (NREL/TP-6A20-46587) LT SMR 870 °C; Zhang et al. 2025 SI Table 2 RunTsing O₂-steam gasifier 900 °C (block = gasifier + autothermal reformer at equilibrium) |
| process | wgs_approach | 0.0 | −50–50 | K | assumption | modelling choice: WGS at equilibrium at the block outlet (as Swanson et al. 2010 (NREL/TP-6A20-46587) models SMR/SWGS); ±50 K approach varied; ±100 K tested as scenarios |
| process | steam_to_dry_feed | 0.17 | 0.10–0.30 | kg kg⁻¹ dry | derived | Swanson et al. 2010 (NREL/TP-6A20-46587) LT design: steam:O₂ = 40:60 by mass with O₂ 0.26 kg kg⁻¹ dry → 0.17 kg kg⁻¹ dry (binds only for the income-group feeds at low plastic shares and for PVC blends; min_steam_to_C sets the steam otherwise) |
| process | min_steam_to_C | 0.4 | 0.3–0.6 | mol H₂O (steam + feed moisture) per mol feed C | assumption | engineering assumption: minimum steam-to-carbon for O₂/steam gasification + reforming; with feed moisture counted, it sets the steam for the US feeds and most blends; steam_to_dry_feed binds instead for the income-group feeds at low plastic shares and for PVC blends (steam is further raised automatically if needed to moderate T_out) |
| process | T_steam | 573.15 | 523.15–673.15 | K | assumption | engineering assumption: process steam ~300 °C (Swanson et al. 2010 (NREL/TP-6A20-46587) dryer steam 200 °C; gasifier steam typically 250-400 °C) |
| process | O2_purity | 0.95 | 0.90–0.995 | mol mol⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) (95% O₂, cryogenic ASU) (balance treated as N₂) |
| process | heat_loss_frac | 0.02 | 0.01–0.04 | of dry feed LHV | assumption | engineering assumption: refractory-lined fluid bed + ATR heat loss 1-4% of fuel input |
| process | char_C_frac_bio | 0.05 | 0.02–0.1 | of biogenic C | assumption | engineering assumption; consistent with Swanson et al. 2010 (NREL/TP-6A20-46587) LT char = 6.3% of feed energy (Table 15) |
| process | char_C_frac_fossil | 0.01 | 0.0–0.03 | of fossil C | assumption | engineering assumption informed by Parrillo et al. 2024 Energy Fuels 38:22172 Table 2 (elutriated carbon fines 0.05-0.2 kg C h⁻¹ from ~26 kg C h⁻¹ fed, <1%) |
| process | ch4_C_frac | 0.02 | 0.01–0.05 | of gas C after reformer | assumption | engineering assumption informed by Swanson et al. 2010 (NREL/TP-6A20-46587) p.27 (SMR at 870 °C, steam:CH₄ 6, about 1.5 mol% CH₄ in the reformer exit gas); expressed here as a share of gas carbon |
| process | tar_C_frac | 0.002 | 0.0005–0.005 | of gas C after reformer | assumption | engineering assumption: >99% tar conversion in catalytic/thermal reformer (Swanson et al. 2010 (NREL/TP-6A20-46587) LT; Amponsah et al. 2026 Frontiers in Fuels 4:1871799) |
| process | hc_C_frac_raw_bio | 0.16 | 0.10–0.25 | of gas C at gasifier exit (CH₄+C2+tar) | derived | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6 low-temperature (LT) fluidised-bed syngas: CH₄ 5.5%, C₂H₆ 0.61%, C₂H₄ 1.3%, tar 0.05% (taken as a C14 species) → 16% of gas C (sizes the reformer; linear mixing by fossil share assumed) |
| process | hc_C_frac_raw_fossil | 0.52 | 0.40–0.60 | of gas C at gasifier exit (CH₄+CnHm+BTX) | derived | Parrillo 2024 Fig.6 (850 °C, dry N₂-free): CO₂ ~39.5, CO ~16, CH₄ ~10.5, CnHm ~17.5 (taken as C2.5), BTX ~1 (C6.5) → 52% of gas C (read from Parrillo 2024 Fig. 6 (±1-2 points) and CnHm taken as C2.5; sizes the reformer cost only) |
| process | N_to_NH3 | 0.5 | 0.2–0.8 | mol mol⁻¹ fuel N | assumption | engineering assumption: fuel-N to NH₃ in O₂/steam fluid beds 20-80% |
| process | P_gasifier | 1.5 | 1.1–3.0 | bar | assumption | engineering assumption: near-atmospheric fluid bed (Zhang 2025 SI: 10 kPa gauge) |
| process | P_FT | 25.0 | 20–30 | bar | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) (25 bar); Zhang 2025 SI Table 2 (2.5 MPa) |
| process | compressor_eff | 0.75 | 0.7–0.8 | isothermal-equivalent | assumption | engineering assumption: multistage intercooled, isothermal-equivalent efficiency |
| process | H2_CO_target | 2.05 | 2.0–2.1 | mol mol⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) (2.1); Zhang 2025 SI Table 2 (2.0) |
| process | agr_CO2_removal | 0.95 | 0.90–0.99 | frac | assumption | engineering assumption: physical-solvent AGR (Rectisol/Selexol-type, as in Zhang et al. 2025 Nat. Sustain. SI) removing 90-99% of CO₂; Swanson et al. 2010 (NREL/TP-6A20-46587) amine design 90% |
| process | ft_CO_conv | 0.70 | 0.60–0.85 | overall with recycle | sourced | Zhang 2025 SI Table 2 (70%); Swanson et al. 2010 (NREL/TP-6A20-46587) overall 66-67% with recycle ratio 1.95 |
| process | ft_H2_conv_max | 0.95 | 0.9–0.98 | frac | assumption | engineering assumption: H₂ utilisation cap in FT loop with recycle |
| process | ft_alpha | 0.90 | 0.85–0.92 | ASF | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) p.28 (alpha ~0.9 at 200 °C; ≥0.85 needed) |
| process | ft_CH4_sel | 0.07 | 0.04–0.12 | C-basis | assumption | engineering assumption: Co LTFT methane selectivity 4-12% (carbon basis) |
| process | boiler_eff | 0.88 | 0.85–0.9 | LHV | assumption | engineering assumption: tail-gas/char boiler, LHV basis |
| process | eta_HP | 0.33 | 0.3–0.38 | power/heat | assumption | engineering assumption: Rankine cycle on HP steam from syngas cooler and boiler |
| process | eta_MP | 0.20 | 0.15–0.25 | power/heat | assumption | engineering assumption: power from FT reactor steam (~20 bar saturated) |
| process | eta_LP_penalty | 0.15 | 0.1–0.2 | power/heat | assumption | engineering assumption: lost power per unit LP/process heat extracted |
| process | T_syngas_cooled | 473.15 | 453.15–523.15 | K | assumption | engineering assumption: syngas cooler exit before quench |
| process | dry_heat_per_kg_water | 3.0 | 2.8–3.5 | MJ kg⁻¹ evaporated | assumption | engineering assumption: steam/belt dryer specific heat demand |
| process | asu_kwh_per_kg_O2 | 0.27 | 0.22–0.38 | kWh kg⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 14 LT: ASU air compressor 6.31 MW for 569 t d⁻¹ O₂ = 0.27 kWh kg⁻¹ (low-pressure gasifier, no O₂ compression); 0.38 incl. O₂ compression to 28 bar |
| process | agr_kwh_per_kg_CO2 | 0.06 | 0.03–0.15 | kWh kg⁻¹ | assumption | engineering assumption: physical-solvent AGR power (refrigeration, pumps) |
| process | co2_comp_kwh_per_kg | 0.11 | 0.09–0.13 | kWh kg⁻¹ CO₂ to 110 bar | assumption | engineering assumption: CO₂ drying and compression to 110 bar, 0.09-0.13 kWh kg⁻¹ |
| process | shred_kwh_per_t | 20.0 | 14–30 | kWh t⁻¹ wet | assumption | engineering assumption; Swanson et al. 2010 (NREL/TP-6A20-46587) Table 14 chopper+grinder = 14 kWh t⁻¹ stover, MSW shredding higher |
| process | bop_frac | 0.03 | 0.02–0.05 | of gross power | assumption | engineering assumption: balance-of-plant power share |
| process | mrf_recovery_metal | 0.90 | 0.85–0.95 | frac | assumption | engineering assumption: MRF recovery of metals 85-95% (eddy-current and magnetic separation); same value as used in Amponsah et al. 2026 Frontiers in Fuels 4:1871799 |
| process | mrf_recovery_glass | 0.85 | 0.7–0.95 | frac | assumption | engineering assumption: MRF glass recovery |
| process | feed_Cl_max_dry | 0.010 |  | kg Cl kg⁻¹ dry feed | assumption | EN ISO 21640:2021 (which replaced EN 15359) SRF chlorine class 3 (≤ 1.0 wt% dry, mean) used as design limit for gasifier feed (design constraint, held fixed in the uncertainty analysis; 0.6 and 1.5 wt% tested as scenarios (upper limits of SRF classes 2 and 4)) |
| process | ref_jet | 0.627 | 0.570–0.627 | mass frac of total LTFT product (excl. H₂, CO, CO₂, H₂O) | sourced | de Klerk 2011 Energy Environ. Sci. 4:1177 Table 20 (uncomplicated LTFT jet-fuel refinery, % of total product excluding H₂, CO, CO₂ and H₂O); low = Table 22 (57.0%) |
| process | ref_gasoline | 0.218 | 0.196–0.218 | mass frac of total LTFT product | sourced | de Klerk 2011 Table 20 (21.8%); low = Table 22 (19.6%) |
| process | ref_diesel | 0.0 | 0.0–0.12 | mass frac of total LTFT product | assumption | de Klerk 2011 Table 20 jet-maximising design: no diesel. High end 0.12 is an assumption for a design that keeps some diesel (Zhang et al. 2025 SI Table 10 reports diesel as 12% of liquid energy) |
| process | ref_lpg_fuelgas | 0.114 | 0.114–0.188 | mass frac of total LTFT product | sourced | de Klerk 2011 Table 20: LPG 1.6 + fuel gas 9.8 (fuel gas includes the FT C1-C2); high = Table 22: LPG 11.4 + fuel gas 7.4 |
| process | ref_unrecovered | 0.043 |  | mass frac of total LTFT product | sourced | de Klerk 2011 Table 20 (unrecovered organics 4.3%) |
| tea | plant_dry_tpd | 2000 |  | dry t d⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) design scale (2000 dry t d⁻¹) |
| tea | online_frac | 0.90 | 0.85–0.92 | – | sourced | Davis et al. 2018 NREL/TP-5100-71949 (0.90, 7884 h yr⁻¹); Swanson et al. 2010 (NREL/TP-6A20-46587) used 0.85 |
| tea | cepci_ratio_2007_to_2023 | 1.519 |  | – | sourced | Chemical Engineering Plant Cost Index annual values 2007 and 2023 (Chemical Engineering magazine; index values not reproduced here under the publisher terms) |
| tea | cepci_ratio_2015_to_2023 | 1.433 |  | – | sourced | Chemical Engineering Plant Cost Index annual values 2015 and 2023 (Chemical Engineering magazine; index values not reproduced here under the publisher terms) |
| tea | cap_A100_preprocessing | 23 |  | MUSD2007 installed @ 2667 wet t d⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A100); basis stream 1 = 2667 Mg d⁻¹ stover at 25% moisture (scale on wet t d⁻¹ into dryer) |
| tea | cap_A200_gasification | 28 |  | MUSD2007 installed @ 395 MW feed LHV | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A200); basis 2000 dry t d⁻¹ × 17.05 MJ kg⁻¹ LHV (Channiwala-Parikh on Table 5 stover) |
| tea | cap_A300_cleaning_agr | 29 |  | MUSD2007 installed @ 2930 t d⁻¹ raw syngas | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A300, incl. quench, amine AGR, LO-CAT); basis Fig.10 stream 13 = 2930 Mg d⁻¹ |
| tea | cap_A400_synthesis | 59 |  | MUSD2007 installed @ 2930 t d⁻¹ raw syngas | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A400: compression, ZnO, SMR, WGS, PSA, FT) |
| tea | cap_A500_hydroprocessing | 30 |  | MUSD2007 installed @ 145 MW liquids | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A500); basis 32.3 MMGGE yr⁻¹ × 120.3 MJ/GGE over 310 d |
| tea | cap_A600_power | 39 |  | MUSD2007 installed @ 31.4 MW gross | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A600); Table 14 gross 31.42 MW |
| tea | cap_A700_asu | 20 |  | MUSD2007 installed @ 569 t d⁻¹ O₂ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT (A700); Fig.10 stream 7 = 569 Mg d⁻¹ O₂ |
| tea | bop_frac_of_installed | 0.119 |  | of other installed | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 17 LT: BOP 27 / 227 |
| tea | reformer_share_A400 | 0.30 | 0.17–0.4 | of A400 | assumption | assumption: SMR + heat-exchange share of Swanson A400; (59 − 49)/59 = 0.17 is the LT-HT difference (lower bound) |
| tea | ref_hc_C_frac_raw | 0.16 |  | – | sourced | Swanson LT reference hydrocarbon carbon share at gasifier exit (process.csv hc_C_frac_raw_bio) |
| tea | cap_mrf | 90 | 45–135 | MUSD2015 @ 2500 t d⁻¹ feedstock | derived | Zhang et al. 2025 Nat. Sustain. SI Table 17: RDF preparation 82 + mechanical biological treatment 8 (equipment investment) for 2500 t d⁻¹ plant (SI Table 15) (equipment investment treated as installed cost (assumption); basis assumed wet MSW; sampled ±50% because the cost basis (installed or equipment, scope overlap with area A100) is uncertain) |
| tea | cap_co2_compression | 25 | 15–40 | MUSD2023 @ 2000 t d⁻¹ CO₂ | assumption | assumption: CO₂ drying + compression to 110 bar, 25 MUSD2023 at 2000 t d⁻¹, exponent 0.7 |
| tea | cap_chlorine | 4 | 2–8 | MUSD2023 @ 10 t d⁻¹ HCl | assumption | assumption: HCl scrubbing/caustic system, 4 MUSD2023 at 10 t d⁻¹ HCl |
| tea | scale_exp | 0.7 | 0.6–0.8 | – | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Eq. 12 uses 0.6-1.0 by equipment; 0.7 for the gasifier and 0.72 for the FT reactor (values cited there) |
| tea | ic_frac_of_tic | 0.421 |  | of TIC | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Tables 10 & 17: IC = 89% of TPEC = 107/254 of TIC |
| tea | contingency | 0.20 | 0.10–0.30 | of TDIC | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 9/10 |
| tea | working_capital | 0.15 |  | of FCI | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 9 |
| tea | irr | 0.10 |  | – | sourced | Davis et al. 2018 NREL/TP-5100-71949 (10% IRR); Swanson et al. 2010 (NREL/TP-6A20-46587) |
| tea | life_yr | 30 |  | yr | sourced | Davis et al. 2018 NREL/TP-5100-71949 (30-year plant life); Swanson et al. 2010 (NREL/TP-6A20-46587) used 20 |
| tea | equity_frac | 0.40 |  | – | sourced | Davis et al. 2018 NREL/TP-5100-71949 (40% equity, 60% debt); Swanson et al. 2010 (NREL/TP-6A20-46587) used 100% equity |
| tea | loan_rate | 0.08 | 0.06–0.1 | – | assumption | Davis et al. 2018 NREL/TP-5100-71949 (8% loan interest); range assumed |
| tea | loan_term | 10 |  | yr | sourced | Davis et al. 2018 NREL/TP-5100-71949 (10-year loan) |
| tea | tax_rate | 0.21 |  | – | sourced | US federal corporate rate since 2018 (21%), as in Davis et al. 2018 NREL/TP-5100-71949 |
| tea | tipping_fee | −62.6 | −93.1–−47.6 | USD t⁻¹ raw MSW (metric) | sourced | EREF 2023 MSW landfill tipping fees per US short ton: national unweighted average $56.80 (342 facilities); Southeast $43.18, Northeast $84.44; converted to metric tonnes (/0.90718) (negative = revenue; 2023 USD; also charged for landfilling the glass recovered in the MRF) |
| tea | plastic_price | 20 | −50–100 | USD t⁻¹ wet plastic | assumption | assumption: MRF residue / mixed plastic waste price (negative = gate fee received) |
| tea | metal_credit | 300 | 150–500 | USD t⁻¹ recovered metal | assumption | assumption: blended ferrous/non-ferrous scrap value at the MRF |
| tea | ash_disposal | 40 | 20–60 | USD t⁻¹ ash | assumption | assumption; Swanson et al. 2010 (NREL/TP-6A20-46587) Table 11 $23.52 t⁻¹ (2007) escalated |
| tea | naoh_price | 0.50 | 0.35–0.7 | USD kg⁻¹ | assumption | assumption: caustic soda 2023 bulk price |
| tea | ft_catalyst | 0.80 |  | USD GJ⁻¹ liquids | derived | derived: Swanson et al. 2010 (NREL/TP-6A20-46587) Table 19 LT Co catalyst 6.13 MUSD2007 per 3-yr change = 2.04 MUSD yr⁻¹ × CEPCI 1.519 / 3.88 PJ liquids per yr (145 MW, 310 d) (USD2023 per GJ liquids) |
| tea | other_varopex | 0.50 | 0.3–1.0 | USD GJ⁻¹ liquids | assumption | assumption: water, solvents, other chemicals |
| tea | hydroprocessing_opex | 4.0 |  | USD2007/bbl liquids | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 11 ($4.00/barrel produced) |
| tea | elec_price_export | 0.04 | 0.03–0.08 | USD kWh⁻¹ | assumption | assumption informed by EIA Short-Term Energy Outlook 2024 as reported by the American Public Power Association (APPA): wholesale prices in most of the Eastern Interconnection $30-40 MWh⁻¹ (2023 similar); Pacific Northwest $82 MWh⁻¹ (price received for exported power) |
| tea | diesel_price | 20.0 | 17.3–21.2 | USD GJ⁻¹ | sourced | EIA US Gulf Coast ULSD spot 2023 annual $2.734/gal (2024: $2.365) / GREET 2025 ULSD LHV 129,488 Btu/gal (136.6 MJ/gal) (USD2023 GJ⁻¹) |
| tea | naphtha_price | 17 | 14–21 | USD GJ⁻¹ | assumption | derived: EIA USGC conventional gasoline spot 2023 $2.485/gal / 118.4 MJ/gal = $21.0 GJ⁻¹; FT naphtha (paraffinic, low octane) taken at ~80% of gasoline (discount to gasoline assumed) |
| tea | labor | 4.0 | 3.0–8.0 | MUSD2024 yr⁻¹ | assumption | assumption: 60 FTE, $4.0M yr⁻¹ including 55% overhead (as in Amponsah et al. 2026 Frontiers in Fuels 4:1871799) (upper end allows for a larger staff or higher burdened salaries; used without deflation to 2023 USD (about 3% difference)) |
| tea | maintenance | 0.02 |  | of TIC yr⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) p.33 (2% of total installed equipment cost) |
| tea | insurance_tax | 0.02 |  | of TIC yr⁻¹ | sourced | Swanson et al. 2010 (NREL/TP-6A20-46587) p.33 (2% of total installed equipment cost) |
| tea | ccs_ts_cost | 10.0 | 10.0–16.5 | USD t⁻¹ CO₂ | sourced | NETL QGESS CO₂ T&S costs (Jul 2024): Midwest $10.00 t⁻¹ (transport 2.35 + storage 7.65), Texas 10.34, North Dakota 12.17, Montana 16.48; real 2023 USD |
| tea | jet_MJ_per_gal | 126.4 |  | MJ LHV/gal | sourced | GREET 2025 Rev1 Fuel_Specs: SPK (FT jet/HRJ) LHV 119,777 Btu/gal, density 2865.6 g/gal (reporting only) |
| tea | mrf_opex | 30 | 20–45 | USD t⁻¹ raw MSW | assumption | assumption: MRF/RDF preparation operating cost |
| tea | elec_price_import | 0.081 | 0.07–0.11 | USD kWh⁻¹ | sourced | EIA Electric Sales, Revenue and Average Price, Table 4: US industrial average 8.13 cents kWh⁻¹ (2024) (price paid for imported power) |
| tea | fossil_jet_price | 20.6 | 17.8–20.6 | USD GJ⁻¹ | sourced | EIA US Gulf Coast kerosene-type jet spot 2023 $2.699/gal (2024: $2.338) / GREET conventional jet LHV 124,307 Btu/gal (131.1 MJ/gal) (EIA US Gulf Coast kerosene-type jet spot: 2024 $2.338/gal = 17.8 USD GJ⁻¹; 2023 = 20.6 USD GJ⁻¹. Figures show the 2023-2024 range) |
| lca | baseline_corsia | 89.0 |  | g CO₂e MJ⁻¹ | sourced | ICAO, CORSIA Sustainability Criteria for CORSIA Eligible Fuels (4th edn, June 2025), Principle 1.1: ≥10% reduction against the baseline life cycle emissions value of 89 gCO₂e MJ⁻¹ for aviation fuel; same value in ICAO Doc 06 (Nov 2025) (accessed 2 Oct 2026) |
| lca | baseline_eu | 94.0 |  | g CO₂e MJ⁻¹ | sourced | Dir. (EU) 2018/2001 consolidated 16 Jul 2024, Annex V, Part C, point 19 (EF(t) = 94); same value in Del. Reg. (EU) 2023/1185, Annex, Part A, point 2 (accessed 2 Oct 2026) |
| lca | grid_EF | 0.397 | 0.33–0.45 | kg CO₂e kWh⁻¹ | sourced | R&D GREET1 2025 Rev1, sheet Electric row 222 (Stationary U.S. Mix, target year 2025): 12210 + 104064 = 116274 g CO₂e/mmBtu at user site / 293.07 kWh/mmBtu (range = uncertainty of the US-average 2025-2030 grid (assumed); cleaner (0.10) and coal-heavy (0.70) grids are run as scenarios, not sampled) |
| lca | msw_collection | 20.0 | 10–40 | kg CO₂e t⁻¹ wet MSW | assumption | assumption: MSW collection and haul, 10-40 kg CO₂e t⁻¹ wet (diesel trucks) |
| lca | mpw_collection_sorting | 60.0 | 30–120 | kg CO₂e t⁻¹ wet plastic | assumption | assumption: separate plastic collection + MRF sorting |
| lca | chemicals_catalysts | 1.5 | 0.5–3.0 | g CO₂e MJ⁻¹ liquids | assumption | assumption: FT catalyst, AGR solvent, caustic |
| lca | fuel_td | 1.0 | 0.5–1.5 | g CO₂e MJ⁻¹ | assumption | assumption: jet transport and distribution |
| lca | ccs_transport_storage | 2.5 | 1–10 | kg CO₂e t⁻¹ CO₂ | derived | Derived from R&D GREET1 2025 Rev1 sheet BECCS (2.2): pipeline 145 km, re-compression 0.752 kWh t⁻¹ CO₂ × 0.397 = 0.30 kg; 100-yr storage leakage 0.2% = 2.0 kg; sum 2.3 kg, central value set at 2.5 (pipeline embodied emissions excluded (small); high value covers longer pipelines) |
| lca | ash_landfill | 5.0 | 2–10 | kg CO₂e t⁻¹ ash | assumption | assumption: ash handling and landfill |
| lca | h2_import_EF | 11.0 |  | kg CO₂e kg⁻¹ H₂ | assumption | assumption: SMR hydrogen; not used in any run (no H₂ import needed) (not used: no run imports hydrogen) |
| lca | wte_net_elec_eff | 0.16 | 0.14–0.22 | LHV basis | derived | derived so that the model reproduces US EPA's "a typical waste-to-energy plant generates about 550 kWh per ton of waste" (short ton; = 606 kWh t⁻¹ = 2.18 MJ kg⁻¹ as received) for EPA combusted MSW: 2.18 MJ kg⁻¹ over the model LHV of that MSW (13.7 MJ kg⁻¹ as received) (calibrated to electricity per kg of waste, which is what the counterfactual needs; equivalent to ~0.18-0.22 on a typical 10-12 MJ kg⁻¹ LHV) |
| lca | wte_bottom_ash_C | 0.01 | 0.0–0.03 | frac of C unburned | assumption | assumption: unburned carbon in WtE bottom ash |
| lca | lf_operation | 5.0 | 2–10 | kg CO₂e t⁻¹ wet waste landfilled | assumption | assumption: landfill operation |
| lca | lf_DOCf | 0.5 |  | frac | sourced | IPCC 2006 Vol. 5 Ch. 3 Sec. 3.2.3: recommended default DOC~f~ = 0.5 (anaerobic SWDS, DOC incl. lignin); long-term stored DOC = W × DOC × (1 − DOC~f~) × MCF (Annex 3A.1 Eq. 3A1.19) (used only in the IPCC bulk-decay scenario; the base case uses material-specific DOC/DOC~f~ (landfill_doc.csv)) |
| lca | lf_F | 0.5 |  | CH₄ fraction in LFG | sourced | IPCC 2006 Vol. 5 Ch. 3 (F = 0.5) and ICAO Doc 07 Sec. 6.1 Eq. 1 |
| lca | lf_MCF | 1.0 |  | managed anaerobic | sourced | ICAO Doc 07 CORSIA Methodology for Actual Life Cycle Emissions Values, Nov 2025, Table 3 (anaerobic managed SWDS = 1.0; from IPCC 2006) |
| lca | lf_OX | 0.1 |  | oxidation in cover | sourced | ICAO Doc 07 CORSIA Methodology for Actual Life Cycle Emissions Values, Nov 2025, Sec. 6.1 Step 6 (10% for modern sanitary landfills, 0% otherwise) |
| lca | lf_capture | 1.0 | 0.85–1.15 | scale on Doc 07 Table 4 collection efficiencies | assumption | assumption: ±15% uncertainty on the ICAO Doc 07 Table 4 lifetime landfill-gas collection efficiencies (category-specific, temperate wet, moderate collection by default); minimal and active collection regimes are run as scenarios (capped at 0.99) |
| lca | lf_capture_energy_eff | 0.255 |  | captured CH₄ LHV to power | sourced | ICAO Doc 07 CORSIA Methodology for Actual Life Cycle Emissions Values, Nov 2025, Sec. 6.1 Eq. 4 example values: net electric efficiency 30% × capacity factor 85% (applies only where captured gas makes power rather than being flared) |
| lca | gwp_ch4_bio | 28 |  | kg CO₂e kg⁻¹ | sourced | ICAO Doc 07 CORSIA Methodology for Actual Life Cycle Emissions Values, Nov 2025, Sec. 2.2.1: AR5 GWP100 (CH₄ 28, N₂O 265) (used in physical and CORSIA accounting; the EU calculation in this model has no methane term (RED Annex V C.4 would use CH₄ 25)) |
| lca | us_plastic_fate_landfill | 0.756 |  | frac of plastic generated | sourced | US EPA Facts and Figures (F&F) 2018 Table 8: 26970 of 35680 thousand short tons landfilled |
| lca | us_plastic_fate_wte | 0.158 |  | frac of plastic generated | sourced | US EPA Facts and Figures (F&F) 2018 Table 8: 5620 of 35680 thousand short tons combusted with energy recovery |
| lca | us_plastic_fate_recycled | 0.087 |  | frac of plastic generated | sourced | US EPA Facts and Figures (F&F) 2018 Table 8: 3090 of 35680 thousand short tons recycled |
| lca | us_msw_fate_landfill | 0.500 |  | frac of MSW generated | sourced | US EPA Facts and Figures (F&F) 2018: 146120 of 292360 thousand short tons landfilled (Tables 1 and 4) |
| lca | us_msw_fate_wte | 0.118 |  | frac of MSW generated | sourced | US EPA Facts and Figures (F&F) 2018: 34550 of 292360 thousand short tons combusted (Table 3) |
| lca | lf_collection | 2 |  | 1 minimal / 2 moderate / 3 active | assumption | ICAO Doc 07 (Nov 2025) Table 4 collection categories; US managed landfills taken as moderate collection (scenario) (scenario switch, not sampled) |
| lca | lf_climate_wet | 1 |  | 1 wet / 0 dry | assumption | ICAO Doc 07 Table 4 climate categories; temperate wet for the US (scenario) (scenario switch, not sampled) |
| lca | lf_docf_scale | 1.0 | 0.75–1.25 | scale on material DOC~f~ | assumption | assumption: ±25% uncertainty on the US EPA WARM material decomposition fractions reproduced in ICAO Doc 07 Table 2 (capped at 1) |
| lca | lf_storage_all_bioC | 0 |  | 0 DOC basis / 1 all biogenic carbon | sourced | ICAO Doc 07 Eq. 3 and IPCC 2006 Vol. 5 Ch. 3 count as stored only the degradable organic carbon that does not decompose, DOC × (1 − DOC~f~); 1 = all undecomposed biogenic carbon (scenario lf_storage_allC) |
| feed | textiles.bio_C | 0.24 | 0.18–0.40 | biogenic share of textile carbon (EPA baseline) | assumption | assumption around the derived 2024 production value (msw_components.csv); upper end allows for older, more cotton-rich garments in the waste stream (the ¹⁴C baseline uses textiles_14C instead) |
| feed | textiles_14C.bio_C | 0.55 | 0.45–0.65 | biogenic share of textile carbon (¹⁴C baseline) | assumption | assumption around the value derived from Fellner & Rechberger 2009 (carbon-weighted 0.52-0.62) |
| feed | rubber_leather.bio_C | 0.30 | 0.15–0.45 | biogenic share of rubber/leather carbon (EPA baseline) | assumption | assumption around the derived 80/20 tyre/leather value |
| feed | plastic.moisture_ar | 2.0 | 1.0–5.0 | wt% as received | assumption | assumption around Tchobanoglous et al. 1993 Table 4-1 (plastics 1-4%, typical 2%); separately collected bales can carry more surface water (applies to plastic in MSW and to added US resin-mix plastic) |
| feed | plastic.ash | 7.6 | 2.0–12.0 | wt% dry | assumption | assumption around Parrillo et al. 2024 (7.6% on MRF-reject plastic); Tchobanoglous 1993 gives inert residue 6-20% (typical 10%) |
| feed | food.moisture_ar | 70.0 | 60.0–78.0 | wt% as received | assumption | assumption around Tchobanoglous 1993 (food 50-80%, typical 70%) and Komilis et al. 2012 (71.2%) |
| feed | msw.plastic_factor | 1.0 | 0.8–1.2 | scale on the plastic share of the MSW composition | assumption | assumption: ±20% uncertainty in survey or material-flow estimates of the plastic share of MSW (cancels in the ¹⁴C-anchored baseline (recalibrated to the ¹⁴C measurement)) |
| feed | msw.food_factor | 1.0 | 0.85–1.15 | scale on the food share of the MSW composition | assumption | assumption: ±15% uncertainty in the food share of MSW |
| feed | msw.misc_inorganic_factor | 1.0 |  | scale on the miscellaneous-inorganic share of the MSW composition | assumption | scenario only (not sampled): scales the inert fines and grit in the composition to test the heating-value check in scripts/hv_check.py (central value 1 leaves the EPA and What a Waste compositions unchanged) |
| feed | msw.organic_Cl | 0.51 | 0.24–0.83 | wt% dry (chlorine of non-plastic combustible MSW components) | derived | derived: common chlorine content of food, paper, yard, wood, textiles, rubber/leather and nappies that makes these components supply 48% of the chlorine in US combusted MSW (EPA 2018 composition), as measured in Brooklyn, NY (plastics 0.46 mass %, 52% of total chlorine; NBS 1985, NBSIR 85-3213); range = 30-60% non-plastic share (the 30% end is an assumption; Baltimore County, where paper was the largest chlorine contributor, supports the upper side) (replaces the chlorine of the component rows (zero except wood at 0.1 wt%); calibration in scripts/calibrate_organic_cl.py) |

## Supplementary Table 9 | Model checks: verification and validation

a, Verification: the code solves the equations as written (closure, thermodynamic data and an independent re-coding of the equations). Computed by `scripts/validate.py` and `scripts/check_equations.py`.

| Check | Quantity | Model | Reference | Unit | Reference source | Note |
|----------------------------|--------------------------------------|-------------------------|---------------------------------|------------------|--------------------------------------------------------------------|-------------------------------------|
| V1 closure | max relative carbon closure error over a 224-case sweep of compositions, polymers, plastic shares and capture (closure is also asserted in every model run) | 4.13e-16 | 0 | - | mass balance | target < 1e-4 |
| V2 thermo | *K*~WGS~ at 1000 K | 1.438 | 1.438 | - | NIST-JANAF 1000 K: dfG CO −200.275, H₂O −192.590, CO₂ −395.886 kJ mol⁻¹ → dG −3.021 kJ mol⁻¹ |  |
| V8 equations | independent re-coding of equations (1)–(22) against the model, all cases and plastic shares | 0 failures | 3,197 comparisons | - | scripts/check_equations.py | relative tolerance 1e-6 (1e-9 for carbon intensities); includes 816 blending limits recomputed from the grid and checked against the root-finding solution |

b, Validation: model predictions against independent data (Figure 3 and Methods). Computed by `scripts/validate.py`. Fuel yield and carbon recovery against published designs are compared in Supplementary Table 21.

| Check | Quantity | Model | Reference | Unit | Reference source | Note |
|------------------------------|-----------------------------------------------|---------------------|---------------------------------|------------------|------------------------------------------------------|--------------------------------------------|
| V3 Swanson HT (1300 °C, O₂ 0.35, steam 0.48 kg kg⁻¹) | H₂ wet mol frac | 0.2809 | 0.31 | mol mol⁻¹ | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6 | equilibrium check; same O₂ and steam as reference |
| V3 Swanson HT (1300 °C, O₂ 0.35, steam 0.48 kg kg⁻¹) | CO wet mol frac | 0.2921 | 0.264 | mol mol⁻¹ | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6 | equilibrium check; same O₂ and steam as reference |
| V3 Swanson HT (1300 °C, O₂ 0.35, steam 0.48 kg kg⁻¹) | CO₂ wet mol frac | 0.1102 | 0.137 | mol mol⁻¹ | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6 | equilibrium check; same O₂ and steam as reference |
| V3 Swanson HT (1300 °C, O₂ 0.35, steam 0.48 kg kg⁻¹) | H₂O wet mol frac | 0.3059 | 0.28 | mol mol⁻¹ | Swanson et al. 2010 (NREL/TP-6A20-46587) Table 6 | equilibrium check; same O₂ and steam as reference |
| V4 Swindon pilot (fixed O₂, steam) | H₂/CO | 1.939 | 2.537 | mol mol⁻¹ | Sebastiani et al. 2021 Fuel Process. Technol. 216:106783 Fig. 5 (digitised) | raw BFB, no reformer; tests WGS-equilibrium assumption |
| V4 Swindon pilot (fixed O₂, steam) | CO₂/CO | 2.524 | 2.573 | mol mol⁻¹ | same |  |
| V4 Swindon pilot (fixed O₂, steam) | H₂O share of H₂+CO+CO₂+CH₄+H₂O | 0.3848 | 0.3411 | mol mol⁻¹ | same |  |
| V4 Swindon pilot (energy balance) | O₂ demand, kg per kg as received | 0.2577 | 0.28 | kg kg⁻¹ | Sebastiani 2021 Table 4 / Sec. 3.1 (0.28) | adiabatic + 2% heat loss at 780 °C, same steam |
| V5 commercial MSW O₂/steam gasifier (900 °C) | H₂ dry vol% (of H₂+CO+CO₂+CH₄) | 45.41 | 35.64 | % | Zhang et al. 2025 Nat. Sustain. SI (RunTsing) | different feed (US residual MSW vs Chinese RDF); plausibility only |
| V5 commercial MSW O₂/steam gasifier (900 °C) | CO dry vol% (of H₂+CO+CO₂+CH₄) | 40.41 | 38.37 | % | Zhang et al. 2025 Nat. Sustain. SI (RunTsing) | different feed (US residual MSW vs Chinese RDF); plausibility only |
| V5 commercial MSW O₂/steam gasifier (900 °C) | CO₂ dry vol% (of H₂+CO+CO₂+CH₄) | 13.08 | 23.31 | % | Zhang et al. 2025 Nat. Sustain. SI (RunTsing) | different feed (US residual MSW vs Chinese RDF); plausibility only |
| V5 commercial MSW O₂/steam gasifier (900 °C) | CH₄ dry vol% (of H₂+CO+CO₂+CH₄) | 1.094 | 2.678 | % | Zhang et al. 2025 Nat. Sustain. SI (RunTsing) | different feed (US residual MSW vs Chinese RDF); plausibility only |
| V6 fossil C share of US combusted MSW | EPA material-flow composition | 0.5504 | 0.4 | frac | US EPA GHGRP Subpart C, 79 WtE plants, 7105 samples (median biogenic 0.60, IQR 0.58-0.63) | independent |
| V6 fossil C share of US combusted MSW | ¹⁴C-anchored (calibrated) | 0.4 | 0.4 | frac | US EPA GHGRP Subpart C, 79 WtE plants, 7105 samples (median biogenic 0.60, IQR 0.58-0.63) | calibrated by construction |
| V7 CORSIA (same plant, NBC 0 vs 1) | intercept, us_residual_2018 | 5.278 | 5.2 | g MJ⁻¹ | ICAO Doc 06 Nov 2025 Table 1 row 1.3 |  |
| V7 CORSIA (same plant, NBC 0 vs 1) | slope, us_residual_2018 | 210.3 | 170.5 | g MJ⁻¹ per unit NBC | ICAO Doc 06 Nov 2025 Table 1 row 1.4 | slope = feed carbon per MJ of products; higher means a less carbon-efficient plant than ICAO's reference |
| V7 CORSIA (same plant, NBC 0 vs 1) | intercept, waw3_HIC | 6.407 | 5.2 | g MJ⁻¹ | ICAO Doc 06 Nov 2025 Table 1 row 1.3 |  |
| V7 CORSIA (same plant, NBC 0 vs 1) | slope, waw3_HIC | 222.4 | 170.5 | g MJ⁻¹ per unit NBC | ICAO Doc 06 Nov 2025 Table 1 row 1.4 | slope = feed carbon per MJ of products; higher means a less carbon-efficient plant than ICAO's reference |
| V7 CORSIA (same plant, NBC 0 vs 1) | intercept, waw3_LMIC | 7.591 | 5.2 | g MJ⁻¹ | ICAO Doc 06 Nov 2025 Table 1 row 1.3 |  |
| V7 CORSIA (same plant, NBC 0 vs 1) | slope, waw3_LMIC | 228.9 | 170.5 | g MJ⁻¹ per unit NBC | ICAO Doc 06 Nov 2025 Table 1 row 1.4 | slope = feed carbon per MJ of products; higher means a less carbon-efficient plant than ICAO's reference |

## Supplementary Table 10 | Stream table of the process flow diagram (Figure 1)

Plant of 2,000 dry t d⁻¹ of feed; US residual MSW (EPA composition) with the US resin mix added at 0, 20 and 40 wt% of plant feed; CO₂ captured. Computed by `scripts/process_streams.py` from the plant model.

| Stream | Description | Unit | 0 wt% | 20 wt% | 40 wt% |
|------------------------|---------------------------------------|------------------|------------------|------------------|------------------|
| S1 | Residual MSW (as received) | t h⁻¹ | 133.9 | 99.7 | 70.0 |
| S2 | Metals and glass recovered | t h⁻¹ | 17.4 | 12.9 | 9.1 |
| S3 | MSW after recovery | t h⁻¹ | 116.5 | 86.8 | 60.9 |
| S4 | Separately collected plastic | t h⁻¹ | – | 21.7 | 40.6 |
| S5 | Blend to dryer (as received) | t h⁻¹ | 116.5 | 108.5 | 101.5 |
| S6 | Water evaporated in dryer | t h⁻¹ | 23.9 | 15.9 | 8.9 |
| S7 | Dried feed (10% moisture) | t h⁻¹ | 92.6 | 92.6 | 92.6 |
| S8 | Oxidant (95 mol% O₂, rest N₂ and Ar) | t h⁻¹ | 47.8 | 55.3 | 61.9 |
|  |   of which O₂ | t h⁻¹ | 45.7 | 52.9 | 59.2 |
| S9 | Steam to gasifier | t h⁻¹ | 17.2 | 20.0 | 22.5 |
| S10 | Raw syngas (wet) | t h⁻¹ | 144.0 | 156.1 | 166.6 |
| S18 | Unconverted char and ash to boiler | t h⁻¹ | 13.5 | 11.8 | 10.4 |
|  |   of which char | t h⁻¹ | 1.23 | 1.07 | 0.94 |
|  | Gasifier balance (S7 + S8 + S9 − S10 − S18) | t h⁻¹ | 0.00 | 0.00 | 0.00 |
| S11 | Quench and scrubber water (condensate with HCl and NH₃) | t h⁻¹ | 23.0 | 22.8 | 22.7 |
|  |   of which HCl and NH₃ removed | t h⁻¹ | 1.05 | 1.11 | 1.16 |
| S19 | Steam to water–gas shift | t h⁻¹ | 28.8 | 32.2 | 35.1 |
| S20 | Shift knock-out water (unreacted steam) to treatment | t h⁻¹ | 14.4 | 16.1 | 17.6 |
|  | H₂S to sulfur recovery | t h⁻¹ | 0.15 | 0.11 | 0.08 |
|  | Tar to boiler | t h⁻¹ | 0.09 | 0.10 | 0.11 |
| S12 | CO₂ from acid-gas removal | t h⁻¹ | 69.1 | 71.6 | 73.8 |
|  |   biogenic share of S12 | % | 44 | 29 | 19 |
| S13 | Clean syngas to FT | t h⁻¹ | 66.1 | 77.5 | 87.5 |
| S14 | Jet fuel | t h⁻¹ | 11.40 | 13.50 | 15.34 |
|  |   jet fuel energy (LHV) | MW | 140 | 166 | 189 |
| S15 | Naphtha | t h⁻¹ | 3.99 | 4.72 | 5.37 |
| S21 | FT reaction water to treatment | t h⁻¹ | 23.1 | 27.4 | 31.1 |
| S22 | FT tail gas and refinery light ends to boiler (by mass balance) | t h⁻¹ | 27.6 | 31.9 | 35.7 |
| S16 | Flue CO₂ (vented) | t h⁻¹ | 44.6 | 50.7 | 56.0 |
| S17 | Ash | t h⁻¹ | 12.3 | 10.8 | 9.4 |
|  | Net power export | MW | 24.9 | 32.0 | 38.2 |
|  | Fossil share of feed carbon | % | 55 | 70 | 81 |

## Supplementary Table 11 | Classes of the blending limit, windows and the root-finding check

a, Monte Carlo draws (2,000 per row, US resin mix) by class: from zero, the fuel meets the target at 0% plastic and the limit is the first crossing of the threshold or the chlorine cap; window, MSW alone misses the target but a range of larger shares meets it, and the limit counts as zero under equation (20); none, no share up to the cap meets the target. The last column gives the largest difference, over all draws, between linear interpolation on the 5-point grid and the limit found by root-finding on the model (Brent's method, tolerance 0.005 percentage points), which is the limit reported everywhere.

| Baseline | Capture | Accounting and counterfactual | Target | From zero | Window | None | Window bounds, median (%) | Largest grid − exact difference (pp) |
|------------------------------|---------------------------|------------------------------------------------|------------------------|------------------|------------------------|------------------|----------------------------|------------------------------------|
| EPA | no | Physical, no counterfactual | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, no counterfactual | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, no counterfactual | 65% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, no counterfactual | 70% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, landfill | 10% below 89 | 139 | 0 | 1861 | – | 0.09 |
| EPA | no | Physical, landfill | 50% below 89 | 1 | 0 | 1999 | – | 0.05 |
| EPA | no | Physical, landfill | 65% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, landfill | 70% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, incineration | 10% below 89 | 2000 | 0 | 0 | – | 0.02 |
| EPA | no | Physical, incineration | 50% below 89 | 1788 | 4 | 208 | 15.2–28.6 | 0.08 |
| EPA | no | Physical, incineration | 65% below 94 | 681 | 7 | 1312 | 7.2–28.1 | 0.09 |
| EPA | no | Physical, incineration | 70% below 94 | 176 | 6 | 1818 | 18.0–29.0 | 0.08 |
| EPA | no | Physical, US fate mix | 10% below 89 | 362 | 0 | 1638 | – | 0.10 |
| EPA | no | Physical, US fate mix | 50% below 89 | 2 | 0 | 1998 | – | 0.08 |
| EPA | no | Physical, US fate mix | 65% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | Physical, US fate mix | 70% below 94 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | CORSIA actual value with LEC (central reading) | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | CORSIA actual value with LEC (central reading) | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | CORSIA actual value with LEC, stored biogenic CO₂ credited | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | CORSIA actual value with LEC, stored biogenic CO₂ credited | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | no | CORSIA default value with LEC | 10% below 89 | 2 | 0 | 1998 | – | 0.05 |
| EPA | no | CORSIA default value with LEC | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | yes | Physical, no counterfactual | 10% below 89 | 2000 | 0 | 0 | – | 0.06 |
| EPA | yes | Physical, no counterfactual | 50% below 89 | 2000 | 0 | 0 | – | 0.09 |
| EPA | yes | Physical, no counterfactual | 65% below 94 | 1939 | 0 | 61 | – | 0.09 |
| EPA | yes | Physical, no counterfactual | 70% below 94 | 1698 | 0 | 302 | – | 0.09 |
| EPA | yes | Physical, landfill | 10% below 89 | 2000 | 0 | 0 | – | 0.06 |
| EPA | yes | Physical, landfill | 50% below 89 | 1992 | 0 | 8 | – | 0.09 |
| EPA | yes | Physical, landfill | 65% below 94 | 1918 | 0 | 82 | – | 0.09 |
| EPA | yes | Physical, landfill | 70% below 94 | 1837 | 0 | 163 | – | 0.09 |
| EPA | yes | Physical, incineration | 10% below 89 | 2000 | 0 | 0 | – | 0.02 |
| EPA | yes | Physical, incineration | 50% below 89 | 2000 | 0 | 0 | – | 0.02 |
| EPA | yes | Physical, incineration | 65% below 94 | 2000 | 0 | 0 | – | 0.02 |
| EPA | yes | Physical, incineration | 70% below 94 | 2000 | 0 | 0 | – | 0.02 |
| EPA | yes | Physical, US fate mix | 10% below 89 | 2000 | 0 | 0 | – | 0.02 |
| EPA | yes | Physical, US fate mix | 50% below 89 | 2000 | 0 | 0 | – | 0.08 |
| EPA | yes | Physical, US fate mix | 65% below 94 | 1999 | 0 | 1 | – | 0.09 |
| EPA | yes | Physical, US fate mix | 70% below 94 | 1997 | 0 | 3 | – | 0.08 |
| EPA | yes | CORSIA actual value with LEC (central reading) | 10% below 89 | 1604 | 0 | 396 | – | 0.07 |
| EPA | yes | CORSIA actual value with LEC (central reading) | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| EPA | yes | CORSIA actual value with LEC, stored biogenic CO₂ credited | 10% below 89 | 2000 | 0 | 0 | – | 0.08 |
| EPA | yes | CORSIA actual value with LEC, stored biogenic CO₂ credited | 50% below 89 | 1868 | 0 | 132 | – | 0.10 |
| EPA | yes | CORSIA default value with LEC | 10% below 89 | 3 | 0 | 1997 | – | 0.06 |
| EPA | yes | CORSIA default value with LEC | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | Physical, no counterfactual | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | Physical, no counterfactual | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | Physical, no counterfactual | 65% below 94 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | Physical, no counterfactual | 70% below 94 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | Physical, landfill | 10% below 89 | 935 | 0 | 1065 | – | 0.10 |
| ¹⁴C | no | Physical, landfill | 50% below 89 | 52 | 0 | 1948 | – | 0.10 |
| ¹⁴C | no | Physical, landfill | 65% below 94 | 14 | 0 | 1986 | – | 0.09 |
| ¹⁴C | no | Physical, landfill | 70% below 94 | 3 | 0 | 1997 | – | 0.07 |
| ¹⁴C | no | Physical, incineration | 10% below 89 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | no | Physical, incineration | 50% below 89 | 1790 | 5 | 205 | 3.5–29.7 | 0.10 |
| ¹⁴C | no | Physical, incineration | 65% below 94 | 692 | 6 | 1302 | 18.7–29.5 | 0.10 |
| ¹⁴C | no | Physical, incineration | 70% below 94 | 186 | 6 | 1808 | 13.5–33.6 | 0.09 |
| ¹⁴C | no | Physical, US fate mix | 10% below 89 | 1404 | 0 | 596 | – | 0.11 |
| ¹⁴C | no | Physical, US fate mix | 50% below 89 | 69 | 0 | 1931 | – | 0.10 |
| ¹⁴C | no | Physical, US fate mix | 65% below 94 | 11 | 0 | 1989 | – | 0.09 |
| ¹⁴C | no | Physical, US fate mix | 70% below 94 | 2 | 0 | 1998 | – | 0.06 |
| ¹⁴C | no | CORSIA actual value with LEC (central reading) | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | CORSIA actual value with LEC (central reading) | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | CORSIA actual value with LEC, stored biogenic CO₂ credited | 10% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | CORSIA actual value with LEC, stored biogenic CO₂ credited | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | no | CORSIA default value with LEC | 10% below 89 | 1596 | 0 | 404 | – | 0.07 |
| ¹⁴C | no | CORSIA default value with LEC | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | yes | Physical, no counterfactual | 10% below 89 | 2000 | 0 | 0 | – | 0.05 |
| ¹⁴C | yes | Physical, no counterfactual | 50% below 89 | 2000 | 0 | 0 | – | 0.08 |
| ¹⁴C | yes | Physical, no counterfactual | 65% below 94 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | Physical, no counterfactual | 70% below 94 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | Physical, landfill | 10% below 89 | 2000 | 0 | 0 | – | 0.07 |
| ¹⁴C | yes | Physical, landfill | 50% below 89 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | Physical, landfill | 65% below 94 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | Physical, landfill | 70% below 94 | 1999 | 0 | 1 | – | 0.10 |
| ¹⁴C | yes | Physical, incineration | 10% below 89 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | yes | Physical, incineration | 50% below 89 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | yes | Physical, incineration | 65% below 94 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | yes | Physical, incineration | 70% below 94 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | yes | Physical, US fate mix | 10% below 89 | 2000 | 0 | 0 | – | 0.03 |
| ¹⁴C | yes | Physical, US fate mix | 50% below 89 | 2000 | 0 | 0 | – | 0.07 |
| ¹⁴C | yes | Physical, US fate mix | 65% below 94 | 2000 | 0 | 0 | – | 0.08 |
| ¹⁴C | yes | Physical, US fate mix | 70% below 94 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | CORSIA actual value with LEC (central reading) | 10% below 89 | 2000 | 0 | 0 | – | 0.08 |
| ¹⁴C | yes | CORSIA actual value with LEC (central reading) | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |
| ¹⁴C | yes | CORSIA actual value with LEC, stored biogenic CO₂ credited | 10% below 89 | 2000 | 0 | 0 | – | 0.07 |
| ¹⁴C | yes | CORSIA actual value with LEC, stored biogenic CO₂ credited | 50% below 89 | 2000 | 0 | 0 | – | 0.09 |
| ¹⁴C | yes | CORSIA default value with LEC | 10% below 89 | 1596 | 0 | 404 | – | 0.07 |
| ¹⁴C | yes | CORSIA default value with LEC | 50% below 89 | 0 | 0 | 2000 | – | 0.00 |

b, Windows in the central case (any composition and polymer). The bounds are reported; the limit under equation (20) is zero.

| Composition | Plastic | Capture | Accounting and counterfactual | Target | Window from (%) | Window to (%) | Limit by equation (20) |
|---------------------------------------|---------------------------|---------------------------|------------------------------------------------|------------------------|------------------------|------------------------|------------------------------|
| HIC | PE | no | Physical, incineration | 65% below 94 | 0.3 | 90.0 | 0.0 |
| HIC | PP | no | Physical, incineration | 65% below 94 | 0.3 | 90.0 | 0.0 |
| HIC | US resin mix | no | Physical, incineration | 65% below 94 | 1.2 | 35.2 | 0.0 |
| LIC | PE | no | Physical, incineration | 65% below 94 | 22.7 | 90.0 | 0.0 |
| LIC | PP | no | Physical, incineration | 65% below 94 | 22.7 | 90.0 | 0.0 |
| LMIC | PE | no | Physical, incineration | 65% below 94 | 10.4 | 90.0 | 0.0 |
| LMIC | PP | no | Physical, incineration | 65% below 94 | 10.4 | 90.0 | 0.0 |
| UMIC | PE | no | Physical, incineration | 65% below 94 | 5.2 | 90.0 | 0.0 |
| UMIC | PP | no | Physical, incineration | 65% below 94 | 5.2 | 90.0 | 0.0 |
| UMIC | US resin mix | no | Physical, incineration | 65% below 94 | 19.5 | 32.1 | 0.0 |

c, Check on the grid: 400 Monte Carlo draws evaluated on a 0.5-point grid as well as the 5-point grid, with capture.

| Baseline | Accounting and counterfactual | Target | Draws | Largest change in limit, 5-pp vs 0.5-pp grid (pp) | Draws whose class changes | Windows found (5-pp / 0.5-pp grid) | Largest interpolation error (pp) | Median limit (%) |
|------------------------------|------------------------------------------------|------------------------|---------------------|---------------------------|---------------------------|---------------------------|---------------------------------------------|------------------------|
| EPA | Physical, landfill | 50% below 89 | 400 | 0.002 | 0 | 0 / 0 | 0.08 | 16.4 |
| EPA | Physical, US fate mix | 50% below 89 | 400 | 0.002 | 0 | 0 / 0 | 0.07 | 25.5 |
| ¹⁴C | CORSIA default value with LEC | 10% below 89 | 400 | 0.002 | 0 | 0 / 0 | 0.07 | 0.9 |
| ¹⁴C | CORSIA actual value with LEC (central reading) | 10% below 89 | 400 | 0.002 | 0 | 0 / 0 | 0.07 | 14.7 |
| EPA | Physical, no counterfactual | 70% below 94 | 400 | 0.002 | 0 | 0 / 0 | 0.09 | 3.0 |
| ¹⁴C | Physical, landfill | 10% below 89 | 400 | 0.001 | 0 | 0 / 0 | 0.06 | 29.9 |

## Supplementary Table 12 | Blending limits when the fate of the added plastic differs from that of the MSW

Physical accounting with capture, US resin mix; blending limit in wt% of plant feed for each target and baseline. The MSW counterfactual and the plastic counterfactual of equation (12) are set independently (ω~M~ and ω~P~). Rows where the two fates are equal reproduce Table 3. (Cl): the chlorine cap binds, with the limit set by carbon intensity alone in brackets.

| MSW otherwise | Added plastic otherwise | 10% below 89, EPA | 50% below 89, EPA | 65% below 94, EPA | 70% below 94, EPA | 10% below 89, ¹⁴C | 50% below 89, ¹⁴C | 65% below 94, ¹⁴C | 70% below 94, ¹⁴C |
|-----------------------------------|-----------------------------------|---------------------|---------------------|---------------------|---------------------|---------------------|---------------------|---------------------|---------------------|
| landfill | landfill | 27.2 (Cl) [46.2] | 17.8 | 11.3 | 8.9 | 30.1 (Cl) [53.1] | 26.7 | 20.5 | 18.2 |
| landfill | US fate mix | 27.2 (Cl) [75.1] | 25.2 | 15.5 | 12.1 | 30.1 (Cl) [79.8] | 30.1 (Cl) [36.3] | 27.1 | 23.9 |
| landfill | incineration | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] |
| US fate mix | landfill | 27.2 (Cl) [50.7] | 23.1 | 16.6 | 14.2 | 30.1 (Cl) [55.2] | 29.4 | 23.2 | 20.9 |
| US fate mix | US fate mix | 27.2 (Cl) [78.2] | 27.2 (Cl) [31.9] | 22.3 | 18.9 | 30.1 (Cl) [81.1] | 30.1 (Cl) [39.3] | 30.1 (Cl) [30.4] | 27.2 |
| US fate mix | incineration | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] |
| incineration | landfill | 27.2 (Cl) [63.4] | 27.2 (Cl) [39.5] | 27.2 (Cl) [33.4] | 27.2 (Cl) [31.1] | 30.1 (Cl) [62.5] | 30.1 (Cl) [38.8] | 30.1 (Cl) [32.8] | 30.1 (Cl) [30.6] |
| incineration | US fate mix | 27.2 (Cl) [85.7] | 27.2 (Cl) [50.5] | 27.2 (Cl) [42.1] | 27.2 (Cl) [39.0] | 30.1 (Cl) [85.2] | 30.1 (Cl) [49.7] | 30.1 (Cl) [41.4] | 30.1 (Cl) [38.4] |
| incineration | incineration | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] |

## Supplementary Table 13 | Plant settings and the blending limit

a, Each plant setting changed alone from the central case (US residual MSW, US resin mix, capture). Yields at 0% plastic on the EPA baseline; limits in wt% of plant feed on the EPA and ¹⁴C-anchored baselines. (Cl): chlorine cap binds; (–): MSW alone misses the target. Slip scenarios: methane and tar after the reformer scale with the hydrocarbons in the raw gas (Methods), relative to MSW alone or to the biomass design case. Gasifier calibrated to the commercial plant: heat loss of the gasification block raised from 2% to 17.6% of the feed's lower heating value, until the CO₂ share of the dry gas matches the commercial MSW gasifier of Figure 3a; the extra loss stands in for burning more of the gas.

| Setting | Jet (MJ per kg dry feed) | Feed C to liquids (%) | AGR CO₂ (kg per kg dry feed) | Physical, no counterfactual, 50% below 89 (EPA / ¹⁴C) | Physical, landfill, 50% below 89 (EPA / ¹⁴C) | Physical, US fate mix, 50% below 89 (EPA / ¹⁴C) | CORSIA actual value with LEC, 10% below 89 (EPA / ¹⁴C) |
|-----------------------------------|---------------------|---------------------------|---------------------|---------------------------------------------------|---------------------------------|---------------------------------|------------------------|
| Central case | 6.06 | 29.5 | 0.83 | 11.5 / 21.6 | 17.8 / 26.7 | 27.2 (Cl) / 30.1 (Cl) | 5.9 / 16.1 |
| Gasifier calibrated to the commercial plant's CO₂ share | 4.79 | 23.3 | 1.02 | 15.0 / 24.8 | 21.3 / 30.0 | 27.2 (Cl) / 30.1 (Cl) | 0.4 / 10.8 |
| CH₄/tar slip rises with blend raw-gas hydrocarbons (vs MSW alone) | 6.06 | 29.5 | 0.83 | 11.5 / 21.6 | 17.8 / 26.7 | 27.2 (Cl) / 30.1 (Cl) | 5.8 / 15.7 |
| CH₄/tar slip scaled to raw-gas hydrocarbons (vs biomass design) | 5.75 | 28.0 | 0.83 | 11.5 / 21.6 | 17.8 / 26.7 | 27.2 (Cl) / 30.1 (Cl) | 2.8 / 13.3 |
| Refinery: de Klerk Table 22 | 5.54 | 26.9 | 0.83 | 10.9 / 21.0 | 17.2 / 26.1 | 27.2 (Cl) / 30.1 (Cl) | 0.7 / 11.1 |
| Refinery keeps 12% diesel | 5.41 | 30.1 | 0.83 | 11.7 / 21.8 | 18.0 / 26.9 | 27.2 (Cl) / 30.1 (Cl) | 7.1 / 17.3 |
| FT alpha 0.85 | 6.06 | 29.5 | 0.83 | 11.6 / 21.6 | 17.8 / 26.8 | 27.2 (Cl) / 30.1 (Cl) | 5.9 / 16.1 |
| FT alpha 0.92 | 6.06 | 29.5 | 0.83 | 11.5 / 21.6 | 17.8 / 26.7 | 27.2 (Cl) / 30.1 (Cl) | 5.9 / 16.1 |
| FT CH₄ selectivity 4% | 6.06 | 29.5 | 0.83 | 11.5 / 21.6 | 17.8 / 26.7 | 27.2 (Cl) / 30.1 (Cl) | 5.9 / 16.1 |
| FT CH₄ selectivity 12% | 5.90 | 28.7 | 0.83 | 11.4 / 21.4 | 17.6 / 26.5 | 27.2 (Cl) / 30.1 (Cl) | 4.3 / 14.6 |
| FT CO conversion 60% | 5.19 | 25.3 | 0.83 | 10.9 / 21.0 | 17.1 / 26.1 | 27.2 (Cl) / 30.1 (Cl) | 0.0 (–) / 8.5 |
| FT CO conversion 85% | 7.36 | 35.9 | 0.83 | 12.5 / 22.6 | 18.8 / 27.7 | 27.2 (Cl) / 30.1 (Cl) | 21.6 / 30.1 (Cl) |
| AGR removes 90% of CO₂ | 6.06 | 29.5 | 0.79 | 8.9 / 19.1 | 15.2 / 24.3 | 27.2 (Cl) / 30.1 (Cl) | 3.2 / 13.7 |
| AGR removes 99% of CO₂ | 6.06 | 29.5 | 0.86 | 13.7 / 23.6 | 20.0 / 28.7 | 27.2 (Cl) / 30.1 (Cl) | 8.2 / 18.2 |

b, Every limit of Table 3 with the gasifier calibrated to the commercial plant. Square brackets: limit set by carbon intensity alone where the chlorine cap binds.

| Baseline | Accounting and counterfactual | CI at 0% plastic (g CO₂e MJ⁻¹) | 10% below 89 | 50% below 89 | 65% below 94 | 70% below 94 |
|------------------------------|------------------------------------------------|---------------------------|---------------------|---------------------|---------------------|---------------------|
| EPA | Physical, no counterfactual | 9.0 | 27.2 (Cl) [37.9] | 15.0 | 9.4 | 7.4 |
| ¹⁴C | Physical, no counterfactual | −26.7 | 30.1 (Cl) [46.2] | 24.8 | 19.6 | 17.6 |
| EPA | Physical, landfill | −8.6 | 27.2 (Cl) [44.4] | 21.3 | 15.6 | 13.5 |
| ¹⁴C | Physical, landfill | −45.3 | 30.1 (Cl) [51.4] | 30.0 | 24.6 | 22.6 |
| EPA | Physical, incineration | −101.4 | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] | 27.2 (Cl) [>90] |
| ¹⁴C | Physical, incineration | −106.1 | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] | 30.1 (Cl) [>90] |
| EPA | Physical, US fate mix | −26.3 | 27.2 (Cl) [75.0] | 27.2 (Cl) [37.0] | 27.2 (Cl) [28.6] | 25.5 |
| ¹⁴C | Physical, US fate mix | −56.9 | 30.1 (Cl) [78.3] | 30.1 (Cl) [44.1] | 30.1 (Cl) [36.2] | 30.1 (Cl) [33.4] |
| EPA | CORSIA default value with LEC | 97.1 | 0.0 (–) | – | – | – |
| ¹⁴C | CORSIA default value with LEC | 78.6 | 0.8 | – | – | – |
| EPA | CORSIA actual value with LEC (central reading) | 79.6 | 0.4 | – | – | – |
| ¹⁴C | CORSIA actual value with LEC (central reading) | 66.1 | 10.8 | – | – | – |
| EPA | CORSIA actual value with LEC, stored biogenic CO₂ credited | 14.8 | 27.2 (Cl) [33.2] | – | – | – |
| ¹⁴C | CORSIA actual value with LEC, stored biogenic CO₂ credited | 0.0 | 30.1 (Cl) [41.2] | – | – | – |

c, Spread of the limit across polymers and across counterfactuals and rule books under selected plant settings (EPA baseline, capture). PVC is excluded from the polymer spread because chlorine holds it below 1%.

| Setting | Spread across PE, PP, PS and PET, landfill, 50% below 89 (pp) | Spread across counterfactuals and rule books, US resin mix, carbon-only limits (pp) |
|-----------------------------------|---------------------------------|---------------------------------------------------|
| Central case | 7.9 | 26.0 |
| Gasifier calibrated to the commercial plant's CO₂ share | 8.8 | 36.6 |
| FT CO conversion 60% | 7.8 | 30.9 |
| FT CO conversion 85% | 8.2 | 30.0 |
| Refinery: de Klerk Table 22 | 7.8 | 30.3 |
| CH₄/tar slip scaled to raw-gas hydrocarbons (vs biomass design) | 7.9 | 29.0 |

d, Jet yield at 0% plastic against FT methane selectivity and chain-growth probability (EPA baseline). The refinery split fixes the product yields while the FT methane and C₂ fit within the refinery's fuel-gas share; beyond that the liquid yield falls. 5.9% of Monte Carlo draws fall in that region. The FT hydrogen limit binds in 0% of draws at any plastic share.

| FT methane selectivity (%) | Jet, α = 0.85 (MJ per kg dry feed) | Jet, α = 0.9 (MJ per kg dry feed) | Jet, α = 0.92 (MJ per kg dry feed) |
|---------------------------------------|---------------------|---------------------|---------------------|
| 4.0 | 6.061 | 6.061 | 6.061 |
| 7.0 | 6.061 | 6.061 | 6.061 |
| 8.0 | 6.045 | 6.061 | 6.061 |
| 9.0 | 5.976 | 6.061 | 6.061 |
| 9.5 | 5.941 | 6.061 | 6.061 |
| 10.0 | 5.907 | 6.042 | 6.061 |
| 11.0 | 5.837 | 5.971 | 6.012 |
| 12.0 | 5.768 | 5.901 | 5.941 |

## Supplementary Table 14 | ¹⁴C measurements: weighting and propagation to the limit

a, Biogenic fraction of CO₂ from US waste-to-energy plants (EPA GHGRP Subpart C, ref. 51), filtered as in Methods.

| Statistic | Value |
|-------------------------------------|---------------------|
| Samples | 7105 |
| Plants | 79 |
| Plant-years | 889 |
| Samples per plant (min, median, max) | 4; 80; 230 |
| Median biogenic fraction, samples weighted equally (central case) | 0.600 |
| Interquartile range, samples | 0.580; 0.630 |
| Median of plant medians | 0.600 |
| Interquartile range of plant medians | 0.580; 0.620 |
| Lowest and highest plant median | 0.500; 0.740 |
| Mean of plant means | 0.597 |
| Median, each plant weighted equally | 0.600 |
| Interquartile range, each plant weighted equally | 0.570; 0.620 |
| Median of plant-year medians | 0.600 |
| Median of plant medians, reported 0.60 values left out | 0.595 |
| Bootstrap 95% interval, median of plant medians (2,000 resamples of plants) | 0.59; 0.61 |
| Bootstrap 95% interval, sample median (plants resampled with all their samples) | 0.60; 0.61 |
| Share of samples at or above 0.594 | 0.606 |
| Share of samples at or above 0.594, reported 0.60 values left out | 0.554 |
| Share of plants with median at or above 0.594 | 0.595 |
| Median by reporting year | 2010 0.625; 2011 0.620; 2012 0.615; 2013 0.610; 2014 0.600; 2015 0.590; 2016 0.590; 2017 0.610; 2018 0.610; 2019 0.610; 2020 0.610; 2021 0.600; 2022 0.600; 2023 0.590 |

b, The ¹⁴C-anchored composition recalibrated to each measured biogenic fraction (plastic share of MSW scaled by the plastic factor) and the resulting limits with capture, US resin mix. The calibration uses EPA's composition of combusted waste (fossil share of carbon 0.550 before calibration); the plant feed uses EPA's composition of landfilled waste (0.554). MSW alone meets the CORSIA threshold under the default value with the landfill emissions credit when its carbon is at least 59.4% biogenic. Swiss plants: ref. 62. (Cl): chlorine cap binds; (–): MSW alone misses the target.

| Biogenic fraction of combusted MSW carbon | Value | Plastic factor | Fossil share of plant-feed carbon at 0% | CORSIA default value with LEC at 0% (g CO₂e MJ⁻¹) | No counterfactual, 50% below 89 | Landfill, 50% below 89 | US fate mix, 50% below 89 | CORSIA default value with LEC | CORSIA actual value with LEC |
|---------------------------------|---------------------|---------------------------|------------------------------------|---------------------------|---------------------------------------------------|---------------------------------|---------------------|---------------------------|------------------------|
| Median of samples (central case) | 0.600 | 0.81 | 0.439 | 79.0 | 21.6 | 26.7 | 30.1 (Cl) | 0.6 | 16.1 |
| 75th percentile of samples | 0.630 | 0.68 | 0.405 | 73.1 | 23.7 | 28.7 | 32.1 (Cl) | 3.4 | 18.4 |
| 25th percentile of samples | 0.580 | 0.90 | 0.461 | 82.8 | 20.0 | 25.3 | 28.7 (Cl) | 0.0 (–) | 14.5 |
| 95th percentile of samples | 0.690 | 0.46 | 0.335 | 60.9 | 27.5 | 32.2 | 35.5 (Cl) | 8.2 | 22.3 |
| 5th percentile of samples | 0.520 | 1.22 | 0.527 | 94.1 | 14.7 | 20.3 | 23.8 (Cl) | 0.0 (–) | 8.9 |
| Median of samples, reported 0.60 values left out | 0.610 | 0.77 | 0.428 | 77.0 | 22.3 | 27.4 | 30.8 (Cl) | 1.5 | 16.9 |
| Median of plant medians | 0.600 | 0.81 | 0.439 | 79.0 | 21.6 | 26.7 | 30.1 (Cl) | 0.6 | 16.1 |
| Median of plant medians, reported 0.60 values left out | 0.595 | 0.83 | 0.445 | 80.0 | 21.2 | 26.4 | 29.8 (Cl) | 0.1 | 15.7 |
| Highest plant mean | 0.729 | 0.34 | 0.287 | 52.7 | 29.6 | 34.2 | 37.5 (Cl) | 11.0 | 24.5 |
| Lowest plant mean | 0.500 | 1.34 | 0.548 | 97.8 | 12.6 | 18.3 | 21.9 (Cl) | 0.0 (–) | 6.8 |
| Swiss plants, mean (Mohn et al. 2012) | 0.520 | 1.22 | 0.527 | 94.1 | 14.7 | 20.3 | 23.8 (Cl) | 0.0 (–) | 8.9 |

## Supplementary Table 15 | Chlorine of non-plastic MSW components

a, Total chlorine of sorted MSW components, wt% on a dry basis (National Bureau of Standards, ref. 39; the report states that its mass-percent values are on a dry basis). NBS reports a combined wood and vegetable fraction, applied here to food and yard waste; wood keeps its own value; rubber, leather and nappies were not sorted and keep the common value in every setting.

| Component in this model | Baltimore County, MD | Brooklyn, NY | Mean | Source |
|---------------------------------|---------------------------------|---------------------------------|------------------|--------------------------------------------------------|
| food | 0.35 | 0.78 | 0.57 | NBS wood/vegetable fraction: Baltimore 0.35 (Table 9); Brooklyn 0.78 (Table 21) |
| yard green | 0.35 | 0.78 | 0.57 | NBS wood/vegetable fraction: Baltimore 0.35 (Table 9); Brooklyn 0.78 (Table 21) |
| paper cardboard | 0.43 | 0.47 | 0.45 | NBS paper: Baltimore 0.43 (Table 9); Brooklyn 0.47 (Table 21; mass-weighted unbleached/bleached) |
| textiles | 0.46 | 0.74 | 0.60 | NBS textiles: Baltimore 0.46 (Table 9); Brooklyn 0.74 (Table 21) |
| wood | 0.10 | 0.10 | 0.10 | Phyllis2 mean of 78 waste-wood records (msw_components.csv); NBS does not separate wood |

b, Limits with capture and the US resin mix when these component values replace the common value. (Cl): the chlorine cap binds, with the limit set by carbon intensity alone in brackets.

| Component chlorine | Combusted MSW, Cl (wt% dry) | Plant feed at 0%, Cl (wt% dry) | US fate mix, 50% below 89, EPA | Chlorine cap, EPA (%) | Landfill, 50% below 89, EPA | US fate mix, 50% below 89, ¹⁴C | Chlorine cap, ¹⁴C (%) |
|---------------------------------|---------------------------------|---------------------|---------------------|------------------------------|---------------------------------|---------------------|------------------------------|
| Baltimore County values | 0.53 | 0.66 | 31.9 | 33.7 | 17.9 | 36.4 (Cl) [39.4] | 36.4 |
| Mean of the two cities | 0.57 | 0.71 | 30.1 (Cl) [31.9] | 30.1 | 17.8 | 32.9 (Cl) [39.4] | 32.9 |
| Brooklyn values | 0.62 | 0.76 | 26.0 (Cl) [31.8] | 26.0 | 17.8 | 28.9 (Cl) [39.3] | 28.9 |

c, Derivation of the common value: the chlorine content of the non-plastic components at which they supply a given share of the chlorine of US combusted MSW, the rest coming from plastics. NBS measured 48% in Brooklyn (total 0.89 wt%, plastics 0.46 wt%) and about 70% in Baltimore County (total 0.45 wt%, plastics 0.14 wt%) (ref. 39); 30% and 60% bound the sampled range. The last row places all of Brooklyn's non-plastic chlorine on the organic components, although 0.13 wt% of the dry waste was in street fines, which this model counts as inert; it is an upper bound.

| Case | Common chlorine of non-plastic components (wt% dry) | Combusted MSW, Cl (wt% dry) | Chlorine cap (% plastic) |
|--------------------------------------|---------------------------------------|---------------------------------|------------------------------|
| Non-plastic components supply 30% of the chlorine (end of sampled range) | 0.24 | 0.45 | – |
| Non-plastic components supply 48% of the chlorine (Brooklyn; central value) | 0.51 | 0.60 | – |
| Non-plastic components supply 60% of the chlorine (end of sampled range) | 0.83 | 0.79 | – |
| All of Brooklyn's non-plastic chlorine (0.43 wt% of dry waste) placed on the organic components | 0.76 | – | 13.1 |

## Supplementary Table 16 | Landfill regime matched to each income group

What a Waste 3.0 country data (ref. 8): shares of landfilled waste sent to open dumpsites, controlled or unspecified landfills (managed, no gas collection) and sanitary landfills with gas collection, averaged over the countries of each income group that report them. The matched counterfactual weights the three regimes by these shares. Physical accounting, capture, US resin mix, the group's own composition. (Cl): the chlorine cap binds, with the limit set by carbon intensity alone in brackets.

| Income group | Countries | Disposal shares: dumpsite / managed without gas / sanitary with gas | Landfill regime | Weight | CI at 0% (g CO₂e MJ⁻¹) | Limit, landfill, 50% below 89 |
|------------------------|---------------------------------|------------------------------|------------------------------|------------------------|---------------------|---------------------------------|
| HIC | 66 | 0.09 / 0.51 / 0.40 | Managed, moderate gas collection (central) | 0.40 | −48.2 | 29.3 |
| HIC | 66 | 0.09 / 0.51 / 0.40 | Managed, no gas collection | 0.51 | −264.3 | 35.2 (Cl) [58.0] |
| HIC | 66 | 0.09 / 0.51 / 0.40 | Unmanaged dumpsite | 0.09 | −229.3 | 35.2 (Cl) [55.0] |
| HIC | 66 | 0.09 / 0.51 / 0.40 | Matched: weighted by the group's disposal shares | – | −174.5 | 35.2 (Cl) [49.5] |
| UMIC | 50 | 0.25 / 0.65 / 0.10 | Managed, moderate gas collection (central) | 0.10 | −77.0 | 32.1 (Cl) [32.6] |
| UMIC | 50 | 0.25 / 0.65 / 0.10 | Managed, no gas collection | 0.65 | −316.6 | 32.1 (Cl) [59.0] |
| UMIC | 50 | 0.25 / 0.65 / 0.10 | Unmanaged dumpsite | 0.25 | −276.6 | 32.1 (Cl) [56.1] |
| UMIC | 50 | 0.25 / 0.65 / 0.10 | Matched: weighted by the group's disposal shares | – | −282.6 | 32.1 (Cl) [56.6] |
| LMIC | 36 | 0.36 / 0.60 / 0.03 | Managed, moderate gas collection (central) | 0.03 | −104.8 | 33.4 (Cl) [34.7] |
| LMIC | 36 | 0.36 / 0.60 / 0.03 | Managed, no gas collection | 0.60 | −371.0 | 33.4 (Cl) [59.7] |
| LMIC | 36 | 0.36 / 0.60 / 0.03 | Unmanaged dumpsite | 0.36 | −325.8 | 33.4 (Cl) [56.9] |
| LMIC | 36 | 0.36 / 0.60 / 0.03 | Matched: weighted by the group's disposal shares | – | −345.4 | 33.4 (Cl) [58.2] |
| LIC | 9 | 0.35 / 0.65 / 0.00 | Managed, moderate gas collection (central) | 0.00 | −172.3 | 36.6 |
| LIC | 9 | 0.35 / 0.65 / 0.00 | Managed, no gas collection | 0.65 | −516.1 | 39.0 (Cl) [59.9] |
| LIC | 9 | 0.35 / 0.65 / 0.00 | Unmanaged dumpsite | 0.35 | −456.9 | 39.0 (Cl) [57.2] |
| LIC | 9 | 0.35 / 0.65 / 0.00 | Matched: weighted by the group's disposal shares | – | −495.4 | 39.0 (Cl) [59.0] |

## Supplementary Table 17 | Costs at the blending limits and the break-even price of plastic

a, Minimum jet selling price with capture (10% internal rate of return, 2023 US dollars) and CO₂ abatement cost relative to fossil jet (89 g CO₂e MJ⁻¹) at no plastic and at the limit for 50% below 89, with the 2023 and 2024 US Gulf Coast jet prices (ref. 43). (Cl): the limit is set by the chlorine cap.

| Baseline | Counterfactual | Limit, 50% below 89 (%) | Fossil jet price (USD GJ⁻¹) | Selling price at 0% (USD GJ⁻¹) | Selling price at the limit (USD GJ⁻¹) | CI at 0% (g CO₂e MJ⁻¹) | CI at the limit (g CO₂e MJ⁻¹) | Abatement cost at 0% (USD t⁻¹ CO₂e) | Abatement cost at the limit (USD t⁻¹ CO₂e) |
|------------------------------|------------------------------------------------|------------------------|------------------------|---------------------------|---------------------------|---------------------|---------------------|---------------------------------|---------------------------------|
| EPA | No counterfactual | 11.5 | 20.6 | 34.47 | 33.73 | 22.1 | 44.5 | 207 | 295 |
| EPA | No counterfactual | 11.5 | 17.8 | 34.47 | 33.73 | 22.1 | 44.5 | 249 | 358 |
| EPA | Landfill | 17.8 | 20.6 | 34.47 | 33.37 | 8.2 | 44.5 | 172 | 287 |
| EPA | Landfill | 17.8 | 17.8 | 34.47 | 33.37 | 8.2 | 44.5 | 206 | 350 |
| EPA | US fate mix | 27.2 (Cl) | 20.6 | 34.47 | 32.86 | −5.8 | 39.1 | 146 | 246 |
| EPA | US fate mix | 27.2 (Cl) | 17.8 | 34.47 | 32.86 | −5.8 | 39.1 | 176 | 302 |
| ¹⁴C | No counterfactual | 21.6 | 20.6 | 34.82 | 33.37 | −5.9 | 44.5 | 150 | 287 |
| ¹⁴C | No counterfactual | 21.6 | 17.8 | 34.82 | 33.37 | −5.9 | 44.5 | 179 | 350 |
| ¹⁴C | Landfill | 26.7 | 20.6 | 34.82 | 33.07 | −20.6 | 44.5 | 130 | 280 |
| ¹⁴C | Landfill | 26.7 | 17.8 | 34.82 | 33.07 | −20.6 | 44.5 | 155 | 343 |
| ¹⁴C | US fate mix | 30.1 (Cl) | 20.6 | 34.82 | 32.88 | −29.7 | 32.6 | 120 | 218 |
| ¹⁴C | US fate mix | 30.1 (Cl) | 17.8 | 34.82 | 32.88 | −29.7 | 32.6 | 143 | 267 |

b, Plastic price (USD per tonne as received, delivered) at which 20% plastic leaves the selling price unchanged, for the tipping fee that the displaced MSW would have paid (ref. 41). Below this price plastic lowers the selling price; above it, raises it. The grid of Figure 12b spans plastic prices of −50 to 100 USD t⁻¹ and tipping fees of 47.6 to 93.1 USD t⁻¹.

| Baseline | Tipping fee (USD t⁻¹) | Region | Break-even plastic price (USD t⁻¹) |
|------------------------------|---------------------------|----------------------------|------------------------------------|
| EPA | 93.1 | Northeast (highest regional) | −25 |
| EPA | 62.6 | US average | 54 |
| EPA | 47.6 | Southeast (lowest regional) | 93 |
| ¹⁴C | 93.1 | Northeast (highest regional) | −29 |
| ¹⁴C | 62.6 | US average | 56 |
| ¹⁴C | 47.6 | Southeast (lowest regional) | 97 |

## Supplementary Table 18 | Convergence of the Monte Carlo and Sobol estimates

a, Percentiles of the blending limit (with capture, US resin mix) from the first N of the 2,000 Monte Carlo draws.

| Case | Draws | 5th percentile (%) | Median (%) | 95th percentile (%) |
|------------------------------------------|---------------------|------------------------------------|------------------------|------------------------------------|
| EPA, Physical, landfill, 50% below 89 | 250 | 6.8 | 16.4 | 27.3 |
| EPA, Physical, landfill, 50% below 89 | 500 | 7.0 | 16.5 | 27.2 |
| EPA, Physical, landfill, 50% below 89 | 1000 | 7.2 | 16.7 | 26.6 |
| EPA, Physical, landfill, 50% below 89 | 1500 | 6.8 | 16.7 | 26.5 |
| EPA, Physical, landfill, 50% below 89 | 2000 | 6.8 | 16.8 | 26.5 |
| EPA, Physical, US fate mix, 50% below 89 | 250 | 14.9 | 25.5 | 33.9 |
| EPA, Physical, US fate mix, 50% below 89 | 500 | 14.3 | 25.4 | 33.7 |
| EPA, Physical, US fate mix, 50% below 89 | 1000 | 13.7 | 25.1 | 33.8 |
| EPA, Physical, US fate mix, 50% below 89 | 1500 | 13.9 | 24.8 | 33.7 |
| EPA, Physical, US fate mix, 50% below 89 | 2000 | 14.0 | 24.8 | 33.7 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | 250 | 7.6 | 15.1 | 23.4 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | 500 | 7.2 | 14.6 | 23.7 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | 1000 | 7.2 | 14.8 | 23.7 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | 1500 | 7.2 | 14.7 | 23.3 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | 2000 | 7.5 | 14.7 | 23.6 |
| EPA, Physical, no counterfactual, 50% below 89 | 250 | 6.6 | 11.4 | 16.4 |
| EPA, Physical, no counterfactual, 50% below 89 | 500 | 6.6 | 11.3 | 16.0 |
| EPA, Physical, no counterfactual, 50% below 89 | 1000 | 6.4 | 11.2 | 16.0 |
| EPA, Physical, no counterfactual, 50% below 89 | 1500 | 6.3 | 11.2 | 16.0 |
| EPA, Physical, no counterfactual, 50% below 89 | 2000 | 6.5 | 11.2 | 16.0 |

b, Total-order Sobol indices of the three leading inputs of each case from the first N base samples of the Sobol sequence (N(D + 2) model evaluations each).

| Case | Input | N = 128 | N = 256 | N = 512 | N = 1024 |
|----------------------------|--------------------------------------------|------------------|------------------|------------------|------------------|
| EPA, Physical, landfill, 50% below 89 | lf_docf_scale | 0.392 | 0.389 | 0.407 | 0.409 |
| EPA, Physical, landfill, 50% below 89 | lf_capture | 0.160 | 0.239 | 0.248 | 0.244 |
| EPA, Physical, landfill, 50% below 89 | msw.organic_Cl | 0.153 | 0.131 | 0.136 | 0.136 |
| EPA, Physical, US fate mix, 50% below 89 | msw.organic_Cl | 0.738 | 0.706 | 0.716 | 0.720 |
| EPA, Physical, US fate mix, 50% below 89 | lf_docf_scale | 0.103 | 0.110 | 0.101 | 0.114 |
| EPA, Physical, US fate mix, 50% below 89 | plastic.ash | 0.083 | 0.085 | 0.083 | 0.084 |
| ¹⁴C, Physical, US fate mix, 50% below 89 | msw.organic_Cl | 0.904 | 0.873 | 0.896 | 0.893 |
| ¹⁴C, Physical, US fate mix, 50% below 89 | plastic.ash | 0.072 | 0.072 | 0.073 | 0.073 |
| ¹⁴C, Physical, US fate mix, 50% below 89 | lf_docf_scale | 0.029 | 0.036 | 0.030 | 0.036 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | ft_CO_conv | 0.563 | 0.619 | 0.620 | 0.631 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | food.moisture_ar | 0.155 | 0.168 | 0.169 | 0.169 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | msw.organic_Cl | 0.047 | 0.037 | 0.035 | 0.035 |
| EPA, Physical, landfill, CI at 20% plastic | lf_docf_scale | 0.389 | 0.454 | 0.436 | 0.429 |
| EPA, Physical, landfill, CI at 20% plastic | lf_capture | 0.174 | 0.250 | 0.257 | 0.255 |
| EPA, Physical, landfill, CI at 20% plastic | food.moisture_ar | 0.120 | 0.138 | 0.138 | 0.137 |
| EPA, Physical, US fate mix, CI at 20% plastic | lf_docf_scale | 0.373 | 0.427 | 0.409 | 0.400 |
| EPA, Physical, US fate mix, CI at 20% plastic | lf_capture | 0.167 | 0.235 | 0.241 | 0.238 |
| EPA, Physical, US fate mix, CI at 20% plastic | food.moisture_ar | 0.120 | 0.135 | 0.134 | 0.133 |
| ¹⁴C, Physical, US fate mix, CI at 20% plastic | lf_docf_scale | 0.438 | 0.485 | 0.468 | 0.461 |
| ¹⁴C, Physical, US fate mix, CI at 20% plastic | lf_capture | 0.202 | 0.278 | 0.285 | 0.284 |
| ¹⁴C, Physical, US fate mix, CI at 20% plastic | food.moisture_ar | 0.078 | 0.085 | 0.085 | 0.085 |
| ¹⁴C, CORSIA actual value with LEC, CI at 20% plastic | ft_CO_conv | 0.601 | 0.666 | 0.661 | 0.667 |
| ¹⁴C, CORSIA actual value with LEC, CI at 20% plastic | food.moisture_ar | 0.128 | 0.138 | 0.139 | 0.139 |
| ¹⁴C, CORSIA actual value with LEC, CI at 20% plastic | ref_lpg_fuelgas | 0.032 | 0.037 | 0.036 | 0.036 |

## Supplementary Table 19 | Independent and jointly sampled waste composition

Blending limit with capture and the US resin mix. Independent factors: the food and plastic shares are scaled independently and the composition renormalised (as in the Monte Carlo analysis). Dirichlet: the whole composition is drawn jointly from a Dirichlet distribution centred on the nominal composition with concentration 839, chosen so that the coefficient of variation of the food share (0.060) matches that of the sampled food-share factor (after renormalisation the independent sampling gives the food share itself a somewhat smaller coefficient of variation); the plastic share then has a coefficient of variation of 0.071. Other inputs at their central values.

| Case | Sampling | Draws | 5th percentile (%) | Median (%) | 95th percentile (%) |
|----------------------------|--------------------------------|---------------------|------------------------------------|------------------------|------------------------------------|
| EPA, Physical, landfill, 50% below 89 | Dirichlet (all components, sum to one) | 500 | 14.7 | 17.9 | 20.8 |
| EPA, Physical, landfill, 50% below 89 | independent factors (food, plastic) | 500 | 15.0 | 17.8 | 20.4 |
| EPA, Physical, US fate mix, 50% below 89 | Dirichlet (all components, sum to one) | 500 | 24.5 | 27.2 | 29.6 |
| EPA, Physical, US fate mix, 50% below 89 | independent factors (food, plastic) | 500 | 25.1 | 27.2 | 29.2 |
| EPA, CORSIA actual value with LEC, 10% below 89 | Dirichlet (all components, sum to one) | 500 | 2.3 | 6.2 | 10.3 |
| EPA, CORSIA actual value with LEC, 10% below 89 | independent factors (food, plastic) | 500 | 2.3 | 6.0 | 9.6 |
| ¹⁴C, Physical, landfill, 50% below 89 | Dirichlet (all components, sum to one) | 500 | 25.5 | 26.7 | 28.1 |
| ¹⁴C, Physical, landfill, 50% below 89 | independent factors (food, plastic) | 500 | 25.9 | 26.7 | 27.4 |
| ¹⁴C, Physical, US fate mix, 50% below 89 | Dirichlet (all components, sum to one) | 500 | 28.8 | 30.1 | 31.5 |
| ¹⁴C, Physical, US fate mix, 50% below 89 | independent factors (food, plastic) | 500 | 29.7 | 30.1 | 30.6 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | Dirichlet (all components, sum to one) | 500 | 15.3 | 16.2 | 19.0 |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | independent factors (food, plastic) | 500 | 15.5 | 16.2 | 17.7 |

## Supplementary Table 20 | What drives the blending limit and what drives carbon intensity

Total-order Sobol indices (Jansen estimator, 1,024 base samples, 95% intervals from 500 bootstrap resamples) of the blending limit and of the jet carbon intensity at a fixed 20% plastic, from the same model evaluations, for each case: the five leading inputs of either quantity. Input names as in Supplementary Table 7.

| Case | Input | ST of the limit (95% interval) | ST of CI at 20% plastic (95% interval) |
|----------------------------|-------------------------------------------------|-------------------------------------|-------------------------------------|
| EPA, Physical, landfill, 50% below 89 | lf_docf_scale | 0.409 (0.371–0.449) | 0.429 (0.390–0.470) |
| EPA, Physical, landfill, 50% below 89 | lf_capture | 0.244 (0.221–0.270) | 0.255 (0.234–0.279) |
| EPA, Physical, landfill, 50% below 89 | msw.organic_Cl | 0.136 (0.110–0.164) | 0.000 (0.000–0.000) |
| EPA, Physical, landfill, 50% below 89 | food.moisture_ar | 0.132 (0.118–0.146) | 0.137 (0.124–0.152) |
| EPA, Physical, landfill, 50% below 89 | msw.plastic_factor | 0.052 (0.047–0.058) | 0.042 (0.038–0.046) |
| EPA, Physical, landfill, 50% below 89 | eta_HP | 0.028 (0.025–0.031) | 0.032 (0.029–0.036) |
| EPA, Physical, US fate mix, 50% below 89 | msw.organic_Cl | 0.720 (0.660–0.794) | 0.000 (0.000–0.000) |
| EPA, Physical, US fate mix, 50% below 89 | lf_docf_scale | 0.114 (0.094–0.132) | 0.400 (0.365–0.439) |
| EPA, Physical, US fate mix, 50% below 89 | plastic.ash | 0.084 (0.075–0.094) | 0.012 (0.010–0.013) |
| EPA, Physical, US fate mix, 50% below 89 | lf_capture | 0.069 (0.058–0.081) | 0.238 (0.218–0.260) |
| EPA, Physical, US fate mix, 50% below 89 | msw.plastic_factor | 0.048 (0.044–0.053) | 0.044 (0.039–0.048) |
| EPA, Physical, US fate mix, 50% below 89 | food.moisture_ar | 0.044 (0.038–0.051) | 0.133 (0.121–0.147) |
| EPA, Physical, US fate mix, 50% below 89 | eta_HP | 0.021 (0.017–0.024) | 0.046 (0.041–0.051) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | msw.organic_Cl | 0.893 (0.836–0.966) | 0.000 (0.000–0.000) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | plastic.ash | 0.073 (0.065–0.081) | 0.004 (0.004–0.004) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | lf_docf_scale | 0.036 (0.027–0.047) | 0.461 (0.421–0.505) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | lf_capture | 0.024 (0.018–0.030) | 0.284 (0.259–0.308) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | food.moisture_ar | 0.009 (0.007–0.011) | 0.085 (0.077–0.094) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | eta_HP | 0.008 (0.006–0.010) | 0.041 (0.037–0.045) |
| ¹⁴C, Physical, US fate mix, 50% below 89 | agr_CO2_removal | 0.006 (0.005–0.008) | 0.029 (0.027–0.033) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | ft_CO_conv | 0.631 (0.588–0.681) | 0.667 (0.622–0.717) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | food.moisture_ar | 0.169 (0.151–0.187) | 0.139 (0.126–0.154) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | msw.organic_Cl | 0.035 (0.022–0.050) | 0.000 (0.000–0.000) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | ref_lpg_fuelgas | 0.034 (0.031–0.038) | 0.036 (0.033–0.040) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | agr_CO2_removal | 0.032 (0.029–0.035) | 0.032 (0.029–0.035) |
| ¹⁴C, CORSIA actual value with LEC, 10% below 89 | ch4_C_frac | 0.029 (0.026–0.032) | 0.030 (0.027–0.033) |

## Supplementary Table 21 | Fuel yield and carbon recovery against published designs

Liquid fuels as a share of the lower heating value of the dry feed and feed carbon recovered in liquid fuels, at no added plastic.

| Design | Feed and gasifier | Liquid fuels (% of feed LHV) | Feed carbon to liquids (%) | Basis |
|------------------------------------------|-----------------------------------------------|------------------------|---------------------------|----------------------------------------|
| This model, central case | US residual MSW (EPA composition), oxygen-blown fluidised bed and autothermal reformer, low-temperature FT | 36.5 | 29.5 | this work; jet 6.06 MJ per kg dry feed |
| This model, gasifier calibrated to the commercial plant | as above, CO₂ share of the gas matched to the commercial MSW gasifier | 28.9 | 23.3 | this work (Supplementary Table 13) |
| Swanson et al. 2010, low-temperature design | corn stover, oxygen-blown fluidised bed, FT | about 37 | – | computed from the reported 32.3 million gallons of gasoline equivalent per year at 2,000 t d⁻¹ dry over 310 days and 17.05 MJ kg⁻¹ (ref. 33) |
| PNNL-39858 (2026), MSW case 1 | MSW, plasma gasification, olefin oligomerisation to jet | 36.4 | 39.3 | reported; imported power (ref. 61) |
| Zhang et al. 2025 | commercial MSW-to-jet plants (gasification–FT) | – | 33 (to jet) | reported in the Supplementary Information (ref. 9) |
| Suresh et al. 2018 | US MSW, conventional gasification–FT | 50–57 | – | reported (ref. 14) |

## Supplementary Table 22 | Accounting ledger

Every emission item of the central case (US residual MSW, EPA composition, US resin mix, capture, waste otherwise landfilled) under each accounting method, g CO₂e per MJ of jet fuel; each column sums, to rounding, to the carbon intensity that the model reports (Total). ‘–’: the item does not exist in that method or is treated as carbon neutral. Physical accounting allocates plant items over the liquid fuels by energy and credits exported power by displacement; CORSIA and EU allocate over liquids and exported power. The EU biofuel part treats all carbon as biogenic (stored CO₂ is a removal); the RCF part treats all carbon as fossil and has no landfill credit (equations (13)–(16)).

| Plastic (%) | Item | Physical (landfill counterfactual) | CORSIA actual value with LEC (central reading) | EU biofuel part | EU RCF part |
|---------------------------|------------------------------------------|---------------------------------------------------|------------------------------|---------------------------|--------------------|
| 0 | Fossil CO₂ in jet fuel, burned | 39.4 | 39.4 | 0.0 | – |
| 0 | Biogenic CO₂ in jet fuel, burned | 0.0 | 0.0 | 0.0 | – |
| 0 | All CO₂ in jet fuel, burned (*e*~u~) | – | – | – | 70.0 |
| 0 | Fossil CO₂ in flue gas | 34.4 | 30.4 | 0.0 | – |
| 0 | Biogenic CO₂ in flue gas | 0.0 | 0.0 | 0.0 | – |
| 0 | All CO₂ in flue gas | – | – | – | 57.8 |
| 0 | AGR CO₂ stored: fossil | 0.0 | 0.0 | – | 0.0 |
| 0 | AGR CO₂ stored: biogenic (removal) | −44.1 | 0.0 | – | 0.0 |
| 0 | AGR CO₂ stored: all carbon (removal) | – | – | −89.4 | – |
| 0 | CO₂ transport and storage | 0.3 | 0.2 | 0.2 | 0.2 |
| 0 | MSW collection | 3.9 | 3.5 | 3.5 | 3.5 |
| 0 | Plastic collection and sorting | 0.0 | 0.0 | 0.0 | 0.0 |
| 0 | Chemicals and catalysts | 1.5 | 1.3 | 1.3 | 1.3 |
| 0 | Ash disposal | 0.1 | 0.1 | 0.1 | 0.1 |
| 0 | Hydrogen import | 0.0 | 0.0 | 0.0 | 0.0 |
| 0 | Electricity: export displaces grid (physical) or import charged | −14.5 | 0.0 | 0.0 | 0.0 |
| 0 | Counterfactual: landfill avoided (physical) or LEC (CORSIA) | −13.9 | −1.8 | 0.0 | 0.0 |
| 0 | Fuel transport and distribution | 1.0 | 1.0 | 1.0 | 1.0 |
| 0 | Total (model) | 8.2 | 74.2 | −83.3 | 133.8 |
| 0 | Allocation basis | jet share of liquids by energy (0.740) | liquids plus exported power (0.654 to jet) | as CORSIA | as CORSIA |
| 20 | Fossil CO₂ in jet fuel, burned | 49.6 | 49.6 | 0.0 | – |
| 20 | Biogenic CO₂ in jet fuel, burned | 0.0 | 0.0 | 0.0 | – |
| 20 | All CO₂ in jet fuel, burned (*e*~u~) | – | – | – | 70.0 |
| 20 | Fossil CO₂ in flue gas | 42.5 | 37.2 | 0.0 | – |
| 20 | Biogenic CO₂ in flue gas | 0.0 | 0.0 | 0.0 | – |
| 20 | All CO₂ in flue gas | – | – | – | 54.9 |
| 20 | AGR CO₂ stored: fossil | 0.0 | 0.0 | – | 0.0 |
| 20 | AGR CO₂ stored: biogenic (removal) | −25.8 | 0.0 | – | 0.0 |
| 20 | AGR CO₂ stored: all carbon (removal) | – | – | −77.5 | – |
| 20 | CO₂ transport and storage | 0.2 | 0.2 | 0.2 | 0.2 |
| 20 | MSW collection | 2.5 | 2.2 | 2.2 | 2.2 |
| 20 | Plastic collection and sorting | 1.6 | 1.4 | 1.4 | 1.4 |
| 20 | Chemicals and catalysts | 1.5 | 1.3 | 1.3 | 1.3 |
| 20 | Ash disposal | 0.1 | 0.1 | 0.1 | 0.1 |
| 20 | Hydrogen import | 0.0 | 0.0 | 0.0 | 0.0 |
| 20 | Electricity: export displaces grid (physical) or import charged | −15.7 | 0.0 | 0.0 | 0.0 |
| 20 | Counterfactual: landfill avoided (physical) or LEC (CORSIA) | −9.4 | −1.1 | 0.0 | 0.0 |
| 20 | Fuel transport and distribution | 1.0 | 1.0 | 1.0 | 1.0 |
| 20 | Total (model) | 48.0 | 91.8 | −71.3 | 131.0 |
| 20 | Allocation basis | jet share of liquids by energy (0.740) | liquids plus exported power (0.647 to jet) | as CORSIA | as CORSIA |

## Supplementary Table 23 | Symbols and units of equations (8)–(16)

Every symbol of the life-cycle equations with its unit; ‘per kg dry plant feed’ refers to the dried blend entering the gasifier.

| Symbol | Meaning | Unit | Equation |
|--------------------------------------------|----------------------------------------|------------------------------|------------------------------|
| CI, *I*~def~, *I*~act~, *I*~bio~, *I*~RCF~, LCEF | carbon intensity or life-cycle value of jet fuel | g CO₂e MJ⁻¹ | 8, 13, 15 |
| *E*~jet~, *E*~liq~, *E*~k~ | lower heating value of jet fuel, of all liquid fuels, of feed component k | MJ per kg dry plant feed | 8, 13, 15, 16 |
| *W*~net~, *W*~exp~ | net and exported electricity | MJ per kg dry plant feed (÷3.6 for kWh) | 9, 13, 14, 15 |
| *e*~i~, *e*~i~^C^, *e*~com~ | emission items | kg CO₂e per kg dry plant feed | 8, 9, 13, 15 |
| *e*~comb~ | fossil CO₂ from burning the fuel | kg CO₂ per kg dry plant feed | 8, 13 |
| *e*~TD~ | fuel transport and distribution | g CO₂e MJ⁻¹ | 8, 13, 15 |
| *e*~u~, *e*~ex-use~, *e*~rigid~ | EU items for fuel combustion, avoided existing use and lost incinerator power | g CO₂e MJ⁻¹ | 15 |
| *C*~fuels~, *C*~AGR~, *C*~flue~ (superscript f or b: fossil or biogenic) | carbon in fuels, AGR CO₂ and flue gas | mol C per kg dry plant feed | 8, 9, 13, 15 |
| *M*~CO₂~ | molar mass of CO₂ (0.044009) | kg mol⁻¹ | 8, 9, 12, 13, 15 |
| *M*~CH₄~/*M*~C~, *M*~CO₂~/*M*~C~ | molar-mass ratios (16.04/12.011, 44.009/12.011) | – | 11, 12 |
| φ~jet~ | jet share of fuel carbon | – | 8, 13, 15 |
| *m*~M~, *m*~P~ | raw MSW (wet, before recovery) and added plastic (as received) | kg per kg dry plant feed | 9, 10, 12 |
| *m*′~j~, *m*~j~^dry^, *m*~M~^dry^, *m*~ar~ | residual MSW or plastic as received and dry; dry raw MSW; as-received feed | kg per kg dry plant feed | 12, 14, 15 |
| *m*~ash~ | ash leaving the plant | kg per kg dry plant feed | 9 |
| *e*~coll,M~, *e*~coll,P~, *e*~op~, *e*~ash~, *e*~TS~ | collection of MSW and of plastic, landfill operation, ash disposal, CO₂ transport and storage | kg CO₂e per kg (of waste, ash or CO₂) | 9, 10, 12 |
| *e*~chem~ | chemicals and catalysts | kg CO₂e per MJ of liquid fuel | 9 |
| EF~grid~ | grid emission factor | kg CO₂e kWh⁻¹ | 9, 10, 12, 14, 15 |
| Γ~cf~, Γ~LF~, Γ~WtE~, Γ~mix~ | counterfactual credits | kg CO₂e per kg dry plant feed | 9, 10, 12 |
| Γ~el~ | landfill-gas power credit in the CORSIA landfill emissions credit | kg CO₂e per kg dry raw MSW | 14 |
| *e*~AGR~ | AGR CO₂ item, vented or captured | kg CO₂e per kg dry plant feed | 9 |
| μ~CH₄~^em^, μ~CH₄~^cap^, μ~CO₂,st~ | methane emitted and captured, CO₂ equivalent of stored carbon | kg per kg wet raw MSW | 10, 11 |
| *x*~k~, *C*~k~^b^ | dry mass and biogenic carbon of component k | kg per kg wet raw MSW | 11 |
| *D*~k~, *G*~k~ | decomposed carbon and methane generated by component k | kg C, kg CH₄ per kg wet raw MSW | 11 |
| DOC~k~, DOC~f,k~ | degradable organic carbon and the fraction of it that decomposes | kg C per kg dry component; – | 11, 14 |
| *W*~k~, *q*~k~ | dry mass fraction of component k in raw MSW; methane generated | –; kg CH₄ per kg dry raw MSW | 14 |
| CH₄^n^, CO₂^n^, CO₂^s^ | net methane, CO₂ from its oxidation, stored CO₂ (CORSIA) | kg per kg dry raw MSW | 14 |
| LEC | landfill emissions credit | g CO₂e MJ⁻¹ | 13, 14 |
| LHV~CH₄~, LHV~ar,j~ | heating value of methane (50) and of the waste as received | MJ kg⁻¹ | 10, 12 |
| 13.9 | energy content of methane in the CORSIA methodology | kWh kg⁻¹ | 14 |
| GWP | global warming potential of methane (28) | kg CO₂e per kg CH₄ | 10, 14 |
| η~LFG~, η~WtE~, η~k~ | landfill-gas power efficiency, incinerator net electrical efficiency, gas-collection efficiency | – | 10, 11, 12, 14 |
| MCF, F, OX, β, λ, *s*~f~, *s*~c~, *s*~LF~ | methane correction factor, methane fraction, oxidation, carbon in bottom ash, storage switch, decay and collection scales, LEC share | – | 10, 11, 12, 14 |
| *c*~j~, *b*~j~, b, *s*~b~ | dry carbon content; biogenic share of carbon; biogenic share of feed carbon; biogenic share of input energy | kg kg⁻¹; – | 12, 13, 16 |
| ω~j~, *f*~LF~^j^, *f*~WtE~^j^ | landfilled share of landfilled plus incinerated waste; national shares | – | 12 |
| 1~CCS~, *S*~EU~ | 1 with capture, else 0; share of the fuel counted towards EU targets | – | 15, 16 |

## Supplementary Table 24 | Parameter and structural uncertainty side by side

Range of the blending limit (wt% of plant feed; US residual MSW, EPA baseline unless the row says otherwise, US resin mix, capture) from each source of uncertainty, with the other inputs at their central values. Sampled inputs are given by the 5th–95th percentiles of the Monte Carlo draws; structural choices by the range over the scenarios or alternatives listed, which need not include the central case where every alternative moves the limit the same way. Where the chlorine cap binds the range includes the cap (27.2% on the EPA baseline).

| Source of uncertainty | Treatment | Landfill, 50% below 89 | US fate mix, 50% below 89 | CORSIA actual value with LEC, 80.1 (central reading) |
|----------------------------------------|-----------------------------------|---------------------------------|------------------------------|------------------------------|
| Central case (EPA baseline) | – | 17.8 | 27.2 (Cl) | 5.9 |
| 84 process, economic, life-cycle and composition inputs | sampled (Monte Carlo, 5th–95th percentiles) | 6.8–26.5 | 14.0–33.7 | 0.0–15.6 |
| Joint sampling of the whole composition | sampled (Dirichlet, 5th–95th percentiles, other inputs central) | 14.7–20.8 | 24.5–29.6 | 2.3–10.3 |
| Fossil baseline of US waste (EPA material flow or ¹⁴C-anchored) | both reported | 17.8–26.7 | 27.2–30.1 | 5.9–16.1 |
| Measured ¹⁴C spread (5th–95th percentiles of samples; ¹⁴C-calibrated compositions, not the EPA baseline) | scenario | 20.3–32.2 | 23.8–35.5 | 8.9–22.3 |
| Counterfactual (none, landfill, incineration, US fate mix) | all reported | 11.5–27.2 | 11.5–27.2 | 4.2–5.9 |
| Fate of the added plastic set apart from the MSW (Supplementary Table 12) | scenario | 17.8–27.2 | 23.1–27.2 | not applicable |
| Landfill decay model, gas collection, storage convention, landfill-gas power, dumpsite (Supplementary Fig. 3) | scenarios | 2.6–27.2 | 18.6–27.2 | 4.2–27.2 |
| Chlorine of non-plastic waste: sampled range as scenarios and measured component values | scenarios | 8.0–17.9 | 8.0–32.0 | 5.8–6.0 |
| Chlorine specification (0.6 and 1.5 wt% instead of 1 wt%) | scenarios | 0.0–17.8 | 0.0–31.9 | 0.0–5.9 |
| Plant settings: FT conversion, AGR removal, refinery, FT selectivity and chain growth, CH₄ and tar slip, calibrated gasifier (Supplementary Table 13) | scenarios | 15.2–21.3 | 27.2 | 0.0–21.6 |
| Equilibrium approach of the shift (±100 K) | scenarios | 17.8–17.9 | 27.2 | 5.8–6.0 |
| Heating value of the waste (EPA reporting default, two ways; Supplementary Table 2) | scenarios | 10.5–15.0 | 23.1–27.3 | 0.0–2.2 |
| Polymer (PE, PP, PS, PET instead of the US resin mix) | all reported | 15.4–23.3 | 27.7–43.8 | 4.6–6.1 |
| CORSIA reading of stored biogenic CO₂ (credited instead of not credited) | alternative reading reported | not applicable | not applicable | 5.9–27.2 |

## Supplementary Note 1 | Worked example

This note follows one case through the calculation: US residual MSW (EPA composition) with the US resin mix, capture of the AGR CO₂, the waste otherwise landfilled, and the target of 50% below 89 g CO₂e MJ⁻¹ (44.5 g CO₂e MJ⁻¹). Values are written by `scripts/worked_example.py`, which checks that each sum equals the model's own result; columns give the plastic share of the plant feed.

Step 1, feed. Adding plastic raises the carbon, hydrogen and chlorine of the dry feed and its fossil share of carbon, and lowers its oxygen, ash and moisture. The raw MSW per kilogram of dry feed falls as plastic replaces it.

| Quantity (per kg dry plant feed) | 0.00% | 15.00% | 17.80% | 20.00% |
|------------------------------|---------------------|------------------------|------------------------|------------------------|
| C (wt% dry) | 52.83 | 57.19 | 57.95 | 58.54 |
| H (wt% dry) | 7.03 | 7.84 | 7.98 | 8.09 |
| O (wt% dry) | 23.70 | 19.96 | 19.31 | 18.80 |
| Cl (wt% dry) | 0.747 | 0.892 | 0.918 | 0.938 |
| Ash (wt% dry) | 14.72 | 13.33 | 13.09 | 12.90 |
| Moisture of the blend as received (%) | 28.5 | 24.5 | 23.8 | 23.2 |
| LHV of dry feed (MJ kg⁻¹) | 22.43 | 25.15 | 25.62 | 25.99 |
| Fossil share of feed carbon | 0.554 | 0.668 | 0.686 | 0.700 |
| Raw MSW before recovery (kg) | 1.606 | 1.294 | 1.239 | 1.197 |
| Added plastic as received (kg) | 0.000 | 0.199 | 0.234 | 0.260 |

Step 2, carbon and products. Every carbon atom is tagged fossil or biogenic and leaves in the liquid fuels, the AGR CO₂ (stored with capture) or the flue gas of the boiler that burns the tail gas, char and tar; the closure is zero to machine precision.

| Carbon (mol per kg dry plant feed) | 0.00% | 15.00% | 17.80% | 20.00% |
|----------------------------|-----------------------|------------------------|------------------------|-------------------------|
| Carbon in feed | 43.98 | 47.61 | 48.25 | 48.74 |
| to liquid fuels, fossil | 7.32 | 10.03 | 10.52 | 10.90 |
| to liquid fuels, biogenic | 5.66 | 4.79 | 4.62 | 4.48 |
| to AGR CO₂ (stored), fossil | 10.62 | 13.11 | 13.52 | 13.84 |
| to AGR CO₂ (stored), biogenic | 8.21 | 6.25 | 5.93 | 5.69 |
| to flue gas, fossil | 6.41 | 8.66 | 9.07 | 9.38 |
| to flue gas, biogenic | 5.76 | 4.77 | 4.59 | 4.45 |
| closure (feed − outputs) | 7.1e-15 | 0.0e+00 | 0.0e+00 | −7.1e-15 |
| Jet fuel (MJ) | 6.061 | 6.915 | 7.065 | 7.181 |
| All liquid fuels (MJ) | 8.195 | 9.351 | 9.553 | 9.709 |
| Net power exported (MJ) | 1.075 | 1.310 | 1.351 | 1.383 |

Step 3, counterfactual. The landfill credit of equation (10) is computed per kilogram of wet raw MSW from equation (11) and scaled by the raw MSW per kilogram of dry feed; added plastic earns only the avoided operation and the MSW collection burden.

| Landfill counterfactual, Γ~LF~ (kg CO₂e per kg dry plant feed) | 0.00% | 15.00% | 17.80% | 20.00% |
|---------------------------------------------------|-----------------------|------------------------|------------------------|------------------------|
| MSW collection credited back | +0.0321 | +0.0259 | +0.0248 | +0.0239 |
| plastic: MSW collection credited back | +0.0000 | +0.0040 | +0.0047 | +0.0052 |
| landfill CH₄ emitted × GWP | +0.5692 | +0.4584 | +0.4390 | +0.4240 |
| power from landfill gas (credit to landfill) | −0.0585 | −0.0471 | −0.0451 | −0.0436 |
| biogenic carbon stored in landfill | −0.4368 | −0.3518 | −0.3369 | −0.3254 |
| landfill operation (MSW) | +0.0080 | +0.0065 | +0.0062 | +0.0060 |
| landfill operation (plastic) | +0.0000 | +0.0010 | +0.0012 | +0.0013 |
| Γ~LF~, sum (equation (10)) | +0.1140 | +0.0968 | +0.0937 | +0.0914 |

Step 4, carbon intensity. Plant items are shared between jet fuel and naphtha by energy (jet share of liquid energy 0.740), while the fossil CO₂ from burning the fuel stays with the fuel that carries the carbon (jet share of fuel carbon 0.742). At the limit, burning the jet fuel (48.6) and the fossil flue gas (41.8) dominate; the stored biogenic CO₂ (−27.3), exported power (−15.6) and the landfill credit (−9.8) offset them.

| Jet carbon intensity (g CO₂e MJ⁻¹) | 0.00% | 15.00% | 17.80% | 20.00% |
|------------------------------------------|---------------------|------------------------|------------------------|------------------------|
| fossil CO₂ from burning the jet fuel | +39.45 | +47.37 | +48.63 | +49.57 |
| fossil CO₂ in flue gas | +34.44 | +40.77 | +41.76 | +42.51 |
| fossil AGR CO₂ vented | +0.00 | +0.00 | +0.00 | +0.00 |
| biogenic AGR CO₂ stored (removal) | −44.11 | −29.44 | −27.34 | −25.80 |
| CO₂ transport and storage | +0.25 | +0.23 | +0.22 | +0.22 |
| MSW collection | +3.92 | +2.77 | +2.59 | +2.46 |
| plastic collection and sorting | +0.00 | +1.27 | +1.47 | +1.61 |
| chemicals and catalysts | +1.50 | +1.50 | +1.50 | +1.50 |
| ash disposal | +0.09 | +0.07 | +0.07 | +0.07 |
| hydrogen import | +0.00 | +0.00 | +0.00 | +0.00 |
| exported power (displaced grid) | −14.47 | −15.45 | −15.59 | −15.70 |
| landfill counterfactual, −Γ~LF~ | −13.91 | −10.35 | −9.81 | −9.41 |
| fuel transport and distribution | +1.00 | +1.00 | +1.00 | +1.00 |
| CI, sum (equations (8) and (9)) | 8.16 | 39.75 | 44.50 | 48.02 |

Step 5, limit. The carbon intensity is 8.16 g CO₂e MJ⁻¹ with no plastic, below the threshold, and rises with the plastic share; root-finding on the model gives the crossing at x* = 17.80%. The dry feed reaches 1 wt% chlorine at 27.21% plastic, above x*, so carbon intensity rather than chlorine sets the limit (Table 3: 17.8%).
