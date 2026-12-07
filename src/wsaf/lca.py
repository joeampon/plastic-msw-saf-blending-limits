from __future__ import annotations
from . import params, feedstock as fs, landfill as lf
from .constants import ATOMIC_MASS as AM

MCO2 = 44.009


def load_lca_params(overrides=None):
    p = {}
    for r in params.load("lca"):
        p[r["name"]] = float(r["value"])
        params.note_use("lca", r, "name")
    if overrides:
        p.update(overrides)
    return p


def _landfill_ch4_kg_per_kg_wet_msw(archetype, lp):
    comp = fs.archetype(archetype)
    tot = sum(comp.values())
    material = lp.get("lf_material_DOCf", 1.0) >= 0.5
    docs = {r["component"]: r for r in params.load("doc")}
    table = lf.doc_table()
    climate, collection = lf.regime(lp)
    scale_f = lp.get("lf_docf_scale", 1.0)
    scale_c = lp.get("lf_capture", 1.0)
    all_c = lp.get("lf_storage_all_bioC", 0.0) >= 0.5
    dissim = bioC = ch4_emit = ch4_cap = stored_doc = 0.0
    for k, w in comp.items():
        if w <= 0:
            continue
        f = fs.plastic_mix("us_residual_2018") if k == "plastic" else fs.component_feed(k)
        dry = w / tot * (1 - f.moisture)
        bio_k = dry * f.dry["C"] * f.bio_C if k != "plastic" else 0.0
        bioC += bio_k
        cat = None
        if material:
            if k not in table:
                continue
            doc_dry, docf, cat = table[k]
            doc_k = min(dry * doc_dry, bio_k)
            d_k = doc_k * min(1.0, docf * scale_f)
            stored_doc += doc_k - d_k
        else:
            if k.startswith("rubber_leather"):
                continue
            params.note_use("doc", docs[k], "component")
            doc_k = min(w / tot * float(docs[k]["DOC_wet"]), bio_k)
            d_k = doc_k * lp["lf_DOCf"]
            stored_doc += doc_k - d_k
            cat = table.get(k, (0, 0, "Paper/textiles"))[2]
        dissim += d_k
        gen = d_k * lp["lf_MCF"] * lp["lf_F"] * 16.04 / 12.011
        ce = min(0.99, lf.lfgce(cat, climate, collection) * scale_c)
        ch4_emit += gen * (1 - ce) * (1 - lp["lf_OX"])
        ch4_cap += gen * ce
    stored_c = max(0.0, bioC - dissim) if all_c else stored_doc
    stored_co2 = stored_c * MCO2 / 12.011
    return ch4_emit, ch4_cap, stored_co2


def counterfactual_kg(r: dict, mode: str, lp: dict, scope: str = "both") -> float:
    if mode == "none":
        return 0.0
    if "+" in mode:
        m_msw, m_pl = mode.split("+")
        em = 0.0
        if scope in ("both", "msw"):
            em += counterfactual_kg(r, m_msw, lp, "msw")
        if scope in ("both", "plastic"):
            em += counterfactual_kg(r, m_pl, lp, "plastic")
        return em
    if mode == "us_mix":
        wp = lp["us_plastic_fate_landfill"] / (lp["us_plastic_fate_landfill"] + lp["us_plastic_fate_wte"])
        wm = lp["us_msw_fate_landfill"] / (lp["us_msw_fate_landfill"] + lp["us_msw_fate_wte"])
        em = 0.0
        if scope in ("both", "msw"):
            em += wm * counterfactual_kg(r, "landfill", lp, "msw") + (1 - wm) * counterfactual_kg(
                r, "incineration", lp, "msw"
            )
        if scope in ("both", "plastic"):
            em += wp * counterfactual_kg(r, "landfill", lp, "plastic") + (1 - wp) * counterfactual_kg(
                r, "incineration", lp, "plastic"
            )
        return em
    msw_wet = r["msw_raw_per_kg_dry"]
    pl_wet = r["plastic_ar_per_kg_dry"]
    em = 0.0
    if scope in ("both", "msw"):
        em += msw_wet * lp["msw_collection"] / 1000
    if scope in ("both", "plastic"):
        em += pl_wet * lp["msw_collection"] / 1000
    if mode == "landfill":
        if scope in ("both", "msw"):
            e, cap, stored = _landfill_ch4_kg_per_kg_wet_msw(r["archetype"], lp)
            lhv_ch4 = 50.0
            em += msw_wet * (
                e * lp["gwp_ch4_bio"]
                - cap * lhv_ch4 * lp["lf_capture_energy_eff"] / 3.6 * lp["grid_EF"]
                - stored * lp.get("lf_count_storage", 1.0)
                + lp["lf_operation"] / 1000
            )
        if scope in ("both", "plastic"):
            em += pl_wet * lp["lf_operation"] / 1000
        return em
    if mode == "incineration":

        def wte(f, wet_kg):
            dry = wet_kg * (1 - f.moisture)
            fossil_co2 = dry * f.dry["C"] * (1 - f.bio_C) * (1 - lp["wte_bottom_ash_C"]) * MCO2 / AM["C"]
            elec_kwh = wet_kg * f.lhv_ar() * lp["wte_net_elec_eff"] / 3.6
            return fossil_co2 - elec_kwh * lp["grid_EF"]

        msw_feed = r["msw_feed"]
        plast = r["plastic_feed"]
        if scope in ("both", "msw"):
            em += wte(msw_feed, r["msw_ar_per_kg_dry"])
        if scope in ("both", "plastic") and pl_wet > 0:
            em += wte(plast, pl_wet)
        return em
    raise ValueError(f"unknown counterfactual {mode!r}; expected 'none', 'landfill', 'incineration' or 'us_mix'")


def carbon_intensity(r: dict, lp: dict, counterfactual="none", scope="both", power_credit=True) -> dict:
    c, e = r["carbon"], r["energy"]
    mj = r["fuels_MJ"]
    liq = sum(mj.values())
    jet = mj["jet"]
    br = {}
    agr_fossil = c["fossil"]["agr"] * MCO2 / 1000
    agr_bio = c["biogenic"]["agr"] * MCO2 / 1000
    if r["ccs"]:
        br["agr_vent_fossil"] = 0.0
        br["ccs_biogenic_removal"] = -agr_bio
        br["ccs_transport_storage"] = (agr_fossil + agr_bio) * lp["ccs_transport_storage"] / 1000
    else:
        br["agr_vent_fossil"] = agr_fossil
        br["ccs_biogenic_removal"] = 0.0
        br["ccs_transport_storage"] = 0.0
    br["flue_fossil"] = c["fossil"]["flue"] * MCO2 / 1000
    br["fuel_combustion_fossil"] = c["fossil"]["fuels"] * MCO2 / 1000
    br["msw_collection"] = r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000
    br["plastic_collection_sorting"] = r["plastic_ar_per_kg_dry"] * lp["mpw_collection_sorting"] / 1000
    br["chemicals"] = liq * lp["chemicals_catalysts"] / 1000
    br["h2_import"] = r["H2_import_kg"] * lp["h2_import_EF"]
    br["ash"] = r["feed"].dry["ash"] * lp["ash_landfill"] / 1000
    br["power"] = -(e["net_power"] / 3.6) * lp["grid_EF"] if (power_credit or e["net_power"] < 0) else 0.0
    br["counterfactual_credit"] = -counterfactual_kg(r, counterfactual, lp, scope)
    plant_total = sum(v for k, v in br.items() if k != "fuel_combustion_fossil")
    comb_jet = br["fuel_combustion_fossil"] * (r["fuels_C_share_jet"])
    ci = (plant_total * jet / liq + comb_jet) / jet * 1000 + lp["fuel_td"]
    shares = {k: (v * jet / liq if k != "fuel_combustion_fossil" else comb_jet) / jet * 1000 for k, v in br.items()}
    shares["fuel_td"] = lp["fuel_td"]
    return {"CI": ci, "breakdown_g_per_MJ": shares}
