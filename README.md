# Plastic blending limits for sustainable aviation fuel from municipal solid waste: code and data

This package holds the model, every input file and the scripts that produce every number, figure and table in the article:

> Amponsah, J., Dubey, P., Shi, J. & Mba Wright, M. *Plastic blending limits for sustainable aviation fuel from municipal solid waste.*

The model describes an oxygen-blown gasification–Fischer–Tropsch plant that turns residual municipal solid waste (MSW), with a share of added waste plastic, into jet fuel. It closes the element balances, tags every carbon atom as fossil or biogenic and finds the blending limit: the largest plastic share at which the fuel still meets a carbon-intensity target. Each case is assessed under physical life-cycle accounting, CORSIA and the EU rules, together with the fuel cost.

## Requirements

- Python 3.12 or newer. The article's results were made with Python 3.13.15 on Linux; the code is written to run unchanged on Windows and macOS.
- The packages in `requirements.txt` (numpy, scipy, pandas, matplotlib). These are the exact versions used for the article.

Install them in a virtual environment, from this folder.

Windows (use `python -m venv .venv` instead of the first line if the `py` launcher is not installed):

```
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

macOS and Linux:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Inside the activated environment, `python` works on every system; every command below assumes it is active.

The code also runs with other recent versions of these packages. With other package versions or another operating system, the figures can differ slightly in rendering and the last digits of some numbers can change.

The figures use the Liberation Sans font (metrically identical to Arial), which is included in `fonts/` so that every operating system draws the same text.

## Reproduce everything

Run every command from this folder, the one that holds this README. The scripts find `src/`, `data/`, `results/` and `figures/` themselves.

```
python reproduce.py
```

This runs all the steps below in order and stops at the first failure.

- **Run time:** about 1 h 30 min on 2 cores. The Sobol analysis takes most of it, and more cores make it faster.
- **Workers:** `reproduce.py` and `scripts/run_all.py` use every core by default (at most 60 on Windows). Pass `--jobs N` to use N worker processes.
- **Same results whatever the worker count:** the random draws are fixed by seeds, so the outputs are the same for any number of workers.
- **Quick check:** `python reproduce.py --mc 200 --sobol 64` takes a few minutes. The Monte Carlo and Sobol results then differ from the article's, and so do the numbers, tables and figures drawn from them. The `--sobol` size must be a power of 2.
- **Keep the article's outputs:** every run, including the quick check, overwrites `results/` and `figures/`. Run the quick check in a copy of this folder, or copy those two folders first.
- **Stopping:** Ctrl-C stops a run. Running the same command again resumes the Sobol step from its saved blocks.

The steps, one by one:

| Step | Command | Writes |
|---|---|---|
| 1 | `python -m unittest discover -s tests` | – (46 unit tests) |
| 2 | `python scripts/calibrate_organic_cl.py` | `results/chlorine_calibration.csv` (the chlorine of non-plastic MSW components used in `data/parameters/feed.csv`) |
| 3 | `python scripts/validate.py` | `results/validation.csv`, `validation_detail.json` |
| 4 | `python scripts/run_all.py --mc 2000 --sobol 1024` | `results/grid.csv`, `envelope.csv`, `scenarios.csv`, `landfill_sensitivity.csv`, `mc_curves.npz`, `mc_xstar.csv`, `mc_limits.npz`, `sobol.csv`, `sobol_evals.npz`, `run_all.log` |
| 5 | `python scripts/hv_check.py` | `results/hv_check.csv` |
| 6 | `python scripts/collect_numbers.py` | `results/numbers.json` |
| 7 | `python scripts/rec_indicative.py` | `results/rec_indicative.csv` |
| 8 | `python scripts/check_equations.py` | – (codes Methods equations (1)–(22) a second time from their printed form, compares them with the model and checks the input values printed in the Methods; exits with an error on any mismatch) |
| 9 | `python scripts/extended_analyses.py` | `results/ext_*.csv` (further analyses: grid, plastic fate, plant settings, ¹⁴C, chlorine, landfill, costs, convergence and emission ledger; see Outputs) |
| 10 | `python scripts/worked_example.py` | `results/worked_example.json`, `worked_example.txt` (Supplementary Note 1) |
| 11 | `python scripts/process_streams.py` | `results/process_streams.json` |
| 12 | `python scripts/make_figures.py` | `figures/*.pdf`, `figures/*.png`, `results/Fig1_process_flow_values.csv` |
| 13 | `python scripts/make_tables.py` | `results/tables.md` |
| 14 | `python scripts/si/build_si.py` | `results/si_tables.md` (Supplementary Tables 1–24 and Note 1) |

Notes on step 4:
- `--only grid,envelope` (for example) runs only the named parts; the parts are `grid`, `envelope`, `scenarios`, `mc` and `sobol`.
- It appends progress lines to `results/run_all.log`. The shipped log holds the article's run; a new run adds its lines below.
- It saves the Sobol work in blocks under `results/sobol_parts/`, so an interrupted run resumes where it stopped. Blocks made with other code or data are discarded, and the folder is removed when the Sobol step finishes.

Later steps read the outputs of earlier ones, so run the steps in order. Step 14 needs steps 1–13. Step 12 needs a complete step 4, because it reads the Sobol sample size from `run_all.log`, and step 9, because Figure 13 reads `ext_tea_at_limits.csv` and `ext_tea_sweep.csv`. Step 9 accepts `--only` with the parts `plant`, `fate`, `c14`, `regime`, `cl`, `tea`, `dense`, `dominance`, `composition`, `convergence`, `h2limit`, `lightends` and `ledger`.

To draw only some figures, name them, for example `python scripts/make_figures.py fig7 sfig1`.

The `results/` folder in this package already holds the outputs of a complete run made with the commands above. The figures are not included: step 12 draws them into `figures/` from these results.

## Figures and tables

Step 12 names each file by its number in the article.

| File | Article |
|---|---|
| `Fig1_process_flow` | Figure 1, process flow of the modelled plant |
| `Fig2_system_boundary` | Figure 2, system boundary, avoided system and accounting rules |
| `Fig3_blending_limit_definition` | Figure 3, how the blending limit is defined |
| `Fig4_model_checks` | Figure 4, model checks against public data |
| `Fig5_blending_physics` | Figure 5, plastic adds fuel and hydrogen, but every added carbon atom is fossil |
| `Fig6_ci_breakdown` | Figure 6, where the emissions come from |
| `Fig7_blending_envelope` | Figure 7, the blending envelope under physical accounting |
| `Fig8_scenarios` | Figure 8, scenarios: the limit when one setting is changed |
| `Fig9_rule_books` | Figure 9, one plant, three rule books |
| `Fig10_corsia_by_composition` | Figure 10, CORSIA values and blending limits by waste composition |
| `Fig11_msw_compositions` | Figure 11, waste compositions |
| `Fig12_what_moves_the_limit` | Figure 12, what moves the limit |
| `Fig13_price_of_the_limit` | Figure 13, the price of the limit |
| `SFig1_target_probability`, `SFig2_landfill_sensitivity` | Supplementary Figures 1 and 2 |

Each figure is drawn 17.1 cm wide (the double-column width of RSC journals) and saved as a vector PDF with embedded fonts and as a 1,200-dpi PNG. Every value drawn is read from `results/` or recomputed with the model.

`results/tables.md` holds Table 1 (design basis and principal inputs) and Table 3 (blending limits) of the article, with Table 3 and its note exactly as printed (`scripts/article_tables.py`). Both are generated from the parameter files and the results. Tables 2 and 4 (how each accounting method treats the plant, and the provisions behind each treatment) contain no computed values. `results/si_tables.md` holds every Supplementary Table and Supplementary Note 1, generated by `scripts/si/build_si.py`.

## Code

`src/wsaf/` is the model:

| Module | Contents |
|---|---|
| `constants.py`, `thermo.py` | Atomic masses (IUPAC); NIST Shomate thermochemistry and equilibrium constants |
| `params.py` | Reads `data/parameters/*.csv` and tracks the status of every input used |
| `feedstock.py` | MSW components, polymers and blends on a dry basis with fossil and biogenic carbon tags; MSW compositions; feed overrides used in the uncertainty analysis |
| `gasifier.py` | Oxygen/steam fluidised-bed gasifier with autothermal reformer: water–gas shift equilibrium, set methane, tar and char, oxygen from the energy balance |
| `synthesis.py` | Gas cleaning, compression, shift to H₂/CO = 2.05, acid-gas removal, cobalt Fischer–Tropsch synthesis and refinery split |
| `plant.py` | Materials recovery facility, blending, gasifier, synthesis and steam cycle; carbon fate by origin; power balance |
| `landfill.py` | Landfill decay data and landfill-gas collection efficiencies |
| `lca.py` | Well-to-wake carbon intensity: energy allocation, exported power, counterfactual for the waste (none, landfill, incineration with energy recovery, US fate mix) and CO₂ storage |
| `policy.py` | CORSIA default and actual values with the landfill emissions credit; EU accounting for the biofuel and recycled-carbon-fuel shares |
| `tea.py` | Capital and operating costs and the minimum jet selling price (discounted cash flow) |
| `envelope.py`, `uncertainty.py` | Targets and thresholds; the blending limit with the chlorine cap; triangular sampling; Sobol indices |

`scripts/` holds the analysis steps listed above and these other files:
- the figure code: `make_figures.py` (the driver, Figure 8 and Supplementary Figures 1–2), `nefigs.py` (Figures 3–7 and 9–13), `diagrams.py` (Figures 1 and 2), `figdata.py` (data and helpers shared by the figure scripts), `figstyle.py` and `pfd_kit.py`;
- `common.py`, which checks that the results a script needs exist;
- two scripts that recompute inputs from their raw sources (see below).

`tests/` holds the unit tests. They cover:
- thermochemistry against JANAF;
- element, carbon and energy closure;
- the rule-book formulas, the landfill emissions credit and its floor, and the refinery basis;
- the landfill decay caps and the blending-limit rule (crossing, chlorine cap, window), including the root-finding solver;
- feed overrides and data-file integrity;
- the Sobol estimators (Ishigami function), triangular sampling and the mapping of the sampled inputs;
- the cost model: the central minimum jet selling prices and the plastic price;
- the raw-MSW mass basis, the landfill-gas collection efficiencies and the GHGRP default heating value.

`scripts/check_equations.py` (step 8) adds a second check of the model against the Methods equations. It uses the model's data lookups and plant results, so it checks the equations, and the input values printed in the Methods, rather than the input data against their sources; its check of the blending limits compares `grid.csv` with `envelope.csv`, so it detects a code change only after step 4 has been rerun.

### Reading the results

- Plastic shares (`x`, `x_star`, `x_min` and the percentiles in `mc_xstar.csv`) are mass fractions of the as-received plant feed, from 0 to 0.9. Carbon intensities are in g CO₂e MJ⁻¹ of jet fuel, and selling prices in 2023 USD per GJ.
- Methods (`method`): `CI_none`, `CI_landfill`, `CI_incineration` and `CI_us_mix` are the physical carbon intensity with each counterfactual for the waste; `corsia_default_*` and `corsia_actual_*` are the CORSIA default and actual values (with `landfill` or `lec`: with the landfill emissions credit; `none`: without it; `biocredit`: if stored biogenic CO₂ were credited).
- Targets (`target`): `CORSIA 10%` and `50%` are 10% and 50% below 89 g CO₂e MJ⁻¹; `EU 65%` and `EU 70%` are 65% and 70% below 94 g CO₂e MJ⁻¹.
- In `grid.csv`, flows are per kg of dry plant feed; `corsia_default_LEC` and `corsia_actual_LEC` are the landfill emissions credit itself; `eu_bio_*` and `eu_rcf_*` are the EU intensities of the biofuel and recycled-carbon-fuel parts, `eu_eligible_*` the share of the fuel that counts and `eu_bio_energy_share` the biogenic share of input energy; `br_*` columns are the contributions to the physical carbon intensity, in g CO₂e MJ⁻¹.
- `x_star_carbon_only` and `status_carbon_only` give the limit without the chlorine cap.

The `status` column of `results/envelope.csv` and `results/scenarios.csv` takes these values:

- `cross`: the carbon intensity crosses the threshold at the limit.
- `none`: no share passes, either because MSW alone misses the target and no window opens, or because a window opens only above the chlorine cap.
- `chlorine`: the chlorine cap (1 wt% of dry feed in the central case), not carbon, sets the limit.
- `all`: every share up to 90% passes.
- `min`: MSW alone fails, but a window from `x_min` to the limit passes. This happens only with the incineration counterfactual and no capture. The Monte Carlo and Sobol analyses count such a case as 0.

## Data

`data/parameters/` holds every model input:
- `process.csv`, `lca.csv`, `tea.csv` and `feed.csv` hold the scalar inputs. Their columns are `name, value, unit, low, high, dist, source, verified, note`.
- The other files hold tables:
  - `msw_components.csv`: ultimate analysis of MSW components;
  - `msw_archetypes.csv`: MSW compositions;
  - `polymers.csv` and `plastic_mix.csv`: polymers and the plastic mix;
  - `real_plastic_feeds.csv`: measured plastic feeds (a model option, not used in the article's results);
  - `doc.csv` and `landfill_doc.csv`: degradable organic carbon and landfill decay.

The `verified` column gives the status of each value:
- `TRUE`: checked against the stated source.
- `DERIVED`: calculated from sourced values; the note shows how.
- `ASSUMPTION`: an engineering or economic assumption, with its range where one is sampled.

The analysis stops if any input lacks one of these statuses. Rows with a `low`–`high` range are sampled in the Monte Carlo and Sobol analyses from triangular distributions with the central value as the mode. The other rows are fixed or are changed in the named scenarios.

`data/raw/` holds tables transcribed from the published sources. Each file names its source in its first lines or in a source column, except the What a Waste file, which is described under "Licences" below.
- `policy/`:
  - ICAO CORSIA methodology tables for the landfill and recycling credits;
  - IPCC 2006 Guidelines Vol. 5, Table 2.4;
  - EU Delegated Regulation 2023/1185, Annex Part B.
- `what_a_waste/waw3_country.csv`: the World Bank What a Waste 3.0 country data set (CC BY 4.0).
- `components/`: Phyllis2 records and summaries, and the 2024 textile fibre mix.

`data/validation/` holds the reference data behind the model checks. `scripts/validate.py` enters the reference values it uses with their sources, and Figure 4 reads the EPA GHGRP file:
- Swanson et al. 2010;
- Sebastiani et al. 2021 (Swindon pilot);
- a commercial MSW gasifier (Zhang et al. 2025);
- the EPA GHGRP ¹⁴C biogenic fractions of US waste-to-energy plants;
- Parrillo et al. 2024, the source of several plastic-feed inputs (plastic ash, unconverted fossil char, hydrocarbons in the raw gas).

Less common abbreviations in the source and note columns: LT and HT, the low- and high-temperature cases of Swanson et al. (2010); F&F, EPA's Advancing Sustainable Materials Management: Facts and Figures; TPEC, TIC, TDIC and FCI, total purchased equipment, total installed, total direct and fixed capital costs; MRF, materials recovery facility; WtE, waste-to-energy; SWDS, solid waste disposal site; LFG, landfill gas.

The Chemical Engineering Plant Cost Index values are licensed, so only the escalation ratios appear in `tea.csv`.

### Checking inputs against the raw sources (optional)

- `python scripts/derive_waw3_archetypes.py` recomputes the What a Waste 3.0 income-group compositions from the country data and prints them, for comparison with `data/parameters/msw_archetypes.csv`.
- `python scripts/fetch_ghgrp_14c.py` downloads the EPA GHGRP biogenic-fraction data again and prints the summary, for comparison with `data/validation/epa_ghgrp_wte_biogenic_fraction.csv`. It needs internet access to data.epa.gov and also writes `results/ghgrp_14c_wte_samples.csv`.

## Modelling notes

These choices are made in the code; the Methods describe the same model.

- The refinery shares of de Klerk (2011) are mass shares of the total Fischer–Tropsch product. The model applies them to the product carbon, which is equivalent for products close to (CH₂)ₙ.
- In the biogenic share of input energy (equation (16)), components whose dry lower heating value would be negative (metal, glass, inert material and the IPCC "other" waste) carry no energy.
- The labour cost (`tea.csv`) is a 2024 value used without deflation to 2023 dollars (about 3% higher).
- Model options that are not rows of the parameter files, with the value the central case uses (the scenarios in `scripts/run_all.py` set some of them):
  - `lf_material_DOCf` (1: material-specific decay data; 0: IPCC bulk decay);
  - `lf_count_storage` (1: landfill carbon storage counted);
  - `lec_MCF` (1: methane correction factor in the CORSIA landfill credit);
  - `lec_climate` and `lec_collection` (climate and gas-collection regime of the CORSIA landfill credit; by default those of the physical landfill model);
  - `glass_disposal_fee` (equal to the tipping fee).

### Constants fixed in the code

Apart from these values, physical constants (molar masses, heating values of pure gases) and the modelling choices stated in the Methods (target cuts, representative product carbon numbers, the scenario settings in `scripts/run_all.py`), every input is a row of `data/parameters/`:

| Value | Where | Source |
|---|---|---|
| CORSIA default value 5.2 + 170.5 × NBC g CO₂e MJ⁻¹ (NBC: non-biogenic share of feed carbon) | `src/wsaf/policy.py` | ICAO CORSIA Default Life Cycle Emissions Values (Nov 2025), Table 1 (gasification–FT, MSW) |
| Landfill credit: 0.0139 MWh per kg methane | `src/wsaf/policy.py` | ICAO CORSIA methodology for actual life cycle emissions values (Nov 2025), Sec. 6.1 |
| Recycling credit loss factor L = 0.75 | `scripts/rec_indicative.py` | Same document, Sec. 6.2 |
| EU thresholds: 65% (biofuel) and 70% (recycled carbon fuel) below the comparator (94 g CO₂e MJ⁻¹, `lca.csv`) | `src/wsaf/policy.py`, `src/wsaf/envelope.py` | Directive (EU) 2018/2001 as amended; Delegated Regulation (EU) 2023/1185 |
| MACRS 7- and 20-year depreciation | `src/wsaf/tea.py` | IRS Publication 946, Table A-1 |
| Construction schedule 8%, 60%, 32% | `src/wsaf/tea.py` | Davis et al. (2018), NREL/TP-5100-71949 |
| Fossil share of carbon in US combusted MSW, 0.40 (¹⁴C calibration) | `src/wsaf/feedstock.py` | EPA GHGRP ¹⁴C results, `data/validation/epa_ghgrp_wte_biogenic_fraction.csv` |
| GHGRP default heating value of MSW, 9.95 mmBtu per short ton | `src/wsaf/feedstock.py` | 40 CFR Part 98, Subpart C, Table C-1 |
| EIA (2007) 11.73 and DOE (2019) 10–13 mmBtu per short ton | `scripts/collect_numbers.py` | US EIA, Methodology for allocating MSW to biogenic and non-biogenic energy (2007); US DOE, Waste-to-Energy from Municipal Solid Wastes (2019) |
| Commercial MSW gasifier gas (H₂ 34.47, CO 37.11, CO₂ 22.55, CH₄ 2.59 vol%) | `scripts/run_all.py`, `scripts/validate.py`, `scripts/collect_numbers.py` | Zhang et al. (2025), Supplementary Information; also in `data/validation/gasifier_reference_compositions.csv` |
| Reference gas compositions and feeds of the model checks | `scripts/validate.py` | Swanson et al. (2010) Tables 5–6; Sebastiani et al. (2021); see `data/validation/` |
| Swiss ¹⁴C fossil share 48 ± 4% | `scripts/nefigs.py` | Mohn et al. (2012), also in `data/validation/epa_ghgrp_wte_biogenic_fraction.csv` |
| Thermochemical data (Shomate coefficients, enthalpies of formation), atomic masses, gas constant | `src/wsaf/thermo.py`, `src/wsaf/gasifier.py`, `src/wsaf/constants.py` | NIST Chemistry WebBook and NIST-JANAF; IUPAC; CODATA 2018 |
| Higher heating value correlation | `src/wsaf/feedstock.py` | Channiwala & Parikh (2002), Fuel 81, 1051–1063 |
| Engineering constants: heat capacity of char 18 J mol⁻¹ K⁻¹ and ash 1.0 kJ kg⁻¹ K⁻¹; compressor inlet 40 °C; 1.10 kg NaOH per kg HCl removed (stoichiometric); liquid-fuel density 0.77 kg L⁻¹ and 159 L per barrel; methane LHV 50 MJ kg⁻¹; landfill-gas collection efficiency at most 0.99 | `src/wsaf/gasifier.py`, `src/wsaf/synthesis.py`, `src/wsaf/tea.py`, `src/wsaf/lca.py` | Standard values |

## Licences

- **Code:** MIT licence (`LICENSE`).
- **The authors' data files and outputs** (`data/parameters/`, the tables the authors compiled in `data/raw/` and `data/validation/`, and `results/`, and the figures the scripts draw): CC BY 4.0 (`LICENSE-data`). Every value keeps the terms of its source.
- **Third-party data:**
  - `data/raw/what_a_waste/waw3_country.csv`: World Bank, What a Waste Global Database, country-level data set of What a Waste 3.0 (Cook et al., 2026), https://datacatalog.worldbank.org/search/dataset/0039597/what-a-waste-global-database. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Exported from the original spreadsheet to CSV; values unchanged.
  - `data/raw/components/phyllis2_*.csv`: records from Phyllis2, database for (treated) biomass, algae, feedstocks for biogas production and biochar (TNO, https://phyllis.nl), used with the citation Phyllis2 asks for.
  - `data/raw/policy/`: values transcribed from ICAO CORSIA documents, IPCC 2006 Guidelines Vol. 5 and EU Delegated Regulation 2023/1185, with their sources in each file.
  - `data/validation/`: values from the cited publications and from EPA GHGRP (US Government data).
- **Fonts:** `fonts/LiberationSans-*.ttf` are licensed under the SIL Open Font License 1.1 (`fonts/OFL.txt`).

## Outputs (`results/`)

| File | Contents |
|---|---|
| `grid.csv` | 2,664 plant cases: 6 MSW compositions × 6 plastics × with and without capture × 37 plastic shares (0–90 wt%); mass and energy balances, carbon fates, costs and carbon intensities under every accounting method |
| `envelope.csv` | Blending limit (`x_star`) for every composition, plastic, capture setting, accounting method and target |
| `scenarios.csv`, `landfill_sensitivity.csv` | One-at-a-time scenarios |
| `mc_curves.npz`, `mc_xstar.csv` | Monte Carlo analysis: 2,000 draws over 84 sampled inputs |
| `sobol.csv` | First-order and total Sobol indices with 95% bootstrap intervals (N = 1,024; 88,064 model evaluations) |
| `validation.csv`, `validation_detail.json` | Model checks |
| `hv_check.csv` | Heating value of the modelled US MSW, central and lowered to the EPA GHGRP default, and the effect on jet yield, selling price and blending limits |
| `rec_indicative.csv` | Indicative CORSIA recycling credit for the recovered metals (not part of the central case) |
| `process_streams.json`, `Fig1_process_flow_values.csv` | Stream table of the plant at 0, 20 and 40 wt% plastic, and the values drawn in Figure 1 |
| `numbers.json` | The computed numbers quoted in the article, collected from the outputs above |
| `tables.md` | Tables 1 and 3 as printed in the article (Table 3 uses the root-finding limits of `envelope.csv`) |
| `si_tables.md` | Supplementary Tables 1–24 and Supplementary Note 1 |
| `chlorine_calibration.csv` | Chlorine of non-plastic MSW components for a non-plastic share of MSW chlorine of 30, 48 and 60%, and the absolute-transfer check |
| `run_all.log` | Progress log of `scripts/run_all.py` |
| `mc_limits.npz`, `sobol_evals.npz` | Every Monte Carlo limit with its class (from zero, window, none) and every Sobol evaluation, for the convergence check |
| `ext_grid_check.csv` | Limits on a 0.5-point grid against the 5-point grid for 400 draws (Supplementary Table 11) |
| `ext_plastic_fate.csv` | Limits with the fates of MSW and added plastic set independently (Supplementary Table 12) |
| `ext_plant_settings.csv`, `ext_dominance.csv`, `ext_dominance_summary.csv`, `ext_refinery_light_ends.csv`, `ext_ft_h2_limited.csv` | Every Table 3 limit under each plant setting; polymer spread; refinery light ends and FT hydrogen limit (Supplementary Table 13) |
| `ext_c14.csv` | ¹⁴C weighting choices and spread propagated to the limits (Supplementary Table 14) |
| `ext_cl_components.csv` | Limits with the NBS component chlorine values (Supplementary Table 15) |
| `ext_landfill_regime.csv` | Landfill regime matched to each income group (Supplementary Table 16) |
| `ext_tea_at_limits.csv`, `ext_tea_sweep.csv` | Costs at the limits; plastic price × tipping fee sweep and break-even prices (Figure 13, Supplementary Table 17) |
| `ext_convergence.csv`, `ext_correlated_composition.csv` | Convergence and joint sampling of the composition (Supplementary Tables 18 and 19) |
| `ext_ledger.csv` | Every emission item under each accounting method (Supplementary Table 22) |
| `worked_example.json`, `worked_example.txt` | The worked example of Supplementary Note 1 |
