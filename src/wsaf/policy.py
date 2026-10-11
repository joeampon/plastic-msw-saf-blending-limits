from __future__ import annotations
from . import feedstock as fs, landfill as lf
from .plant import MSW_PLASTIC_MIX

MCO2 = 44.009
CORSIA_DEFAULT = (5.2, 170.5)


def _dry_composition(archetype):
    comp = fs.archetype(archetype)
    dry = {}
    for k, w in comp.items():
        if w <= 0:
            continue
        f = fs.plastic_mix(MSW_PLASTIC_MIX) if k == "plastic" else fs.component_feed(k)
        dry[k] = w * (1 - f.moisture)
    tot_dry = sum(dry.values())
    return {k: v / tot_dry for k, v in dry.items()}, tot_dry / sum(comp.values())


def lec_kg_per_kg_dry_feed(r, lp, climate=None, collection=None, ox=None, mcf=None):
    table = lf.doc_table()
    c0, k0 = lf.regime(lp)
    climate = climate or lp.get("lec_climate", c0)
    collection = collection or lp.get("lec_collection", k0)
    mcf = lp.get("lec_MCF", 1.0) if mcf is None else mcf
    ox = (lp["lf_OX"] if mcf >= 1.0 else 0.0) if ox is None else ox
    W, dry_per_wet = _dry_composition(r["archetype"])
    msw_dry_raw = r["msw_raw_per_kg_dry"] * dry_per_wet
    ch4n = co2s = q_cap = 0.0
    for k, (doc, docf, cat) in table.items():
        if k not in W:
            continue
        fk = fs.component_feed(k)
        doc = min(doc, fk.dry["C"] * fk.bio_C)
        q = W[k] * doc * docf * lp["lf_F"] * mcf * 16 / 12
        ce = lf.lfgce(cat, climate, collection)
        ch4n += q * (1 - ce) * (1 - ox)
        q_cap += q * ce
        co2s += W[k] * doc * (1 - docf) * 44 / 12
    co2n = ch4n * 44 / 16
    elec = 0.0139 * 1000 * lp["lf_capture_energy_eff"] * q_cap * lp["grid_EF"]
    return msw_dry_raw * (ch4n * lp["gwp_ch4_bio"] - co2n - co2s - elec), {
        "CH4n_kg_per_kg_dry_msw": ch4n,
        "CO2s": co2s,
        "CO2n": co2n,
        "elec_credit": elec,
        "net_per_kg_dry_msw": ch4n * lp["gwp_ch4_bio"] - co2n - co2s - elec,
    }


def _products(r):
    mj = r["fuels_MJ"]
    liq = sum(mj.values())
    export = max(r["energy"]["net_power"], 0.0)
    return mj["jet"], liq, liq + export


def _plant_items(r, lp, ccs_bio_credit=True):
    c, e = r["carbon"], r["energy"]
    agr_f = c["fossil"]["agr"] * MCO2 / 1000
    agr_b = c["biogenic"]["agr"] * MCO2 / 1000
    it = {
        "agr_vent_fossil": 0.0 if r["ccs"] else agr_f,
        "flue_fossil": c["fossil"]["flue"] * MCO2 / 1000,
        "ccs_ts": (agr_f + agr_b) * lp["ccs_transport_storage"] / 1000 if r["ccs"] else 0.0,
        "ccs_bio": -agr_b if (r["ccs"] and ccs_bio_credit) else 0.0,
        "msw_collection": r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000,
        "plastic_collection": r["plastic_ar_per_kg_dry"] * lp["mpw_collection_sorting"] / 1000,
        "chemicals": sum(r["fuels_MJ"].values()) * lp["chemicals_catalysts"] / 1000,
        "h2": r["H2_import_kg"] * lp["h2_import_EF"],
        "ash": r["feed"].dry["ash"] * lp["ash_landfill"] / 1000,
        "power_import": (-e["net_power"] / 3.6) * lp["grid_EF"] if e["net_power"] < 0 else 0.0,
    }
    return it


def corsia(r, lp, counterfactual="none", method="actual", climate=None, collection=None, ccs_bio_credit=False):
    jet, _, prod = _products(r)
    nbc = 1 - r["feed"].bio_C
    if method == "default":
        core = CORSIA_DEFAULT[0] + CORSIA_DEFAULT[1] * nbc
    else:
        it = _plant_items(r, lp, ccs_bio_credit)
        plant = sum(it.values())
        jet_C = r["carbon"]["fossil"]["fuels"] * r["fuels_C_share_jet"]
        comb = jet_C * MCO2 / 1000
        core = (plant / prod + comb / jet) * 1000 + lp["fuel_td"]
    lec = 0.0
    if counterfactual in ("landfill", "us_mix"):
        num, _ = lec_kg_per_kg_dry_feed(r, lp, climate, collection)
        share = (
            1.0
            if counterfactual == "landfill"
            else lp["us_msw_fate_landfill"] / (lp["us_msw_fate_landfill"] + lp["us_msw_fate_wte"])
        )
        lec = share * max(0.0, num) / prod * 1000
    return {"LCEF": max(0.0, core - lec), "core": core, "LEC": lec, "NBC": nbc, "floored": core - lec < 0}


def bio_energy_share(r, p):
    comp = dict(fs.archetype(r["archetype"]))
    comp["metal"] *= 1 - p["mrf_recovery_metal"]
    comp["glass"] *= 1 - p["mrf_recovery_glass"]
    parts = []
    for k, w in comp.items():
        if w <= 0:
            continue
        f = fs.plastic_mix(MSW_PLASTIC_MIX) if k == "plastic" else fs.component_feed(k)
        parts.append((w * (1 - f.moisture), f))
    tot_dry_comp = sum(m for m, _ in parts)
    msw_dry = r["msw_ar_per_kg_dry"] * (1 - r["msw_feed"].moisture)
    E_bio = E_tot = 0.0
    for m, f in parts:
        e = msw_dry * m / tot_dry_comp * max(0.0, f.lhv_dry())
        E_tot += e
        E_bio += e * f.bio_C
    pl = r["plastic_feed"]
    e = r["plastic_ar_per_kg_dry"] * (1 - pl.moisture) * max(0.0, pl.lhv_dry())
    E_tot += e
    E_bio += e * pl.bio_C
    return E_bio / E_tot


def eu(r, lp, p, counterfactual="none", ex_use="fuel"):
    jet, _, prod = _products(r)
    it = _plant_items(r, lp, ccs_bio_credit=True)
    c = r["carbon"]
    common = sum(v for k, v in it.items() if k not in ("agr_vent_fossil", "flue_fossil", "ccs_bio"))
    agr_all = c["agr"] * MCO2 / 1000
    flue_all = c["flue"] * MCO2 / 1000
    jet_C_all = c["fuels"] * r["fuels_C_share_jet"] * MCO2 / 1000
    bio_plant = common + (-agr_all if r["ccs"] else 0.0)
    I_bio = bio_plant / prod * 1000 + lp["fuel_td"]
    rcf_plant = common + (0.0 if r["ccs"] else agr_all) + flue_all
    e_u = jet_C_all / jet * 1000
    if ex_use not in ("fuel", "broad"):
        raise ValueError(f"ex_use must be 'fuel' or 'broad', got {ex_use!r}")
    e_ex_use = rigid = 0.0
    if counterfactual == "incineration":
        e_ex_use = e_u
        if ex_use == "broad":
            e_ex_use += (agr_all + flue_all) * (1 - lp["wte_bottom_ash_C"]) / prod * 1000
        lost_kwh = r["feed"].lhv_ar() * r["kg_ar_per_kg_dry"] * lp["wte_net_elec_eff"] / 3.6
        rigid = lost_kwh * lp["grid_EF"] / prod * 1000
    I_rcf = rcf_plant / prod * 1000 + e_u - e_ex_use + rigid + lp["fuel_td"]
    sb = bio_energy_share(r, p)
    thr_bio, thr_rcf = 0.35 * lp["baseline_eu"], 0.30 * lp["baseline_eu"]
    return {
        "I_bio": I_bio,
        "I_rcf": I_rcf,
        "bio_energy_share": sb,
        "bio_pass": I_bio <= thr_bio,
        "rcf_pass": I_rcf <= thr_rcf,
        "eligible_share": sb * (I_bio <= thr_bio) + (1 - sb) * (I_rcf <= thr_rcf),
        "thr_bio": thr_bio,
        "thr_rcf": thr_rcf,
    }
