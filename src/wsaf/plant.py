from __future__ import annotations
from . import params, feedstock as fs, gasifier as gz, synthesis as sy, thermo as th
from .constants import ATOMIC_MASS as AM

LHV = {"H2": 241.83, "CO": 282.98, "CH4": 802.3}


def load_process_params(overrides: dict | None = None) -> dict:
    p = {}
    for r in params.load("process"):
        p[r["name"]] = float(r["value"])
        params.note_use("process", r, "name")
    if overrides:
        p.update(overrides)
    return p


MSW_PLASTIC_MIX = "us_residual_2018"


def residual_msw(archetype: str, p: dict):
    comp = fs.archetype(archetype)
    tot = sum(comp.values())
    rec = {"metal": comp["metal"] * p["mrf_recovery_metal"], "glass": comp["glass"] * p["mrf_recovery_glass"]}
    comp = dict(comp)
    comp["metal"] -= rec["metal"]
    comp["glass"] -= rec["glass"]
    remaining = sum(comp.values())
    return (
        fs.msw(comp, plastic_region=MSW_PLASTIC_MIX, name=f"residual_{archetype}"),
        {k: v / tot for k, v in rec.items()},
        remaining / tot,
    )


def run_case(archetype: str, plastic: str, x: float, ccs: bool, p: dict) -> dict:
    msw, recovered, msw_residual_share = residual_msw(archetype, p)
    plast = fs.added_plastic(plastic)
    feed = fs.blend_as_received({msw: 1 - x, plast: x}) if x > 0 else msw
    if x >= 1:
        feed = plast
    kg_ar_per_kg_dry = 1 / (1 - feed.moisture)
    res = {
        "msw_feed": msw,
        "plastic_feed": plast,
        "x": x,
        "archetype": archetype,
        "plastic": plastic,
        "ccs": ccs,
        "feed": feed,
        "kg_ar_per_kg_dry": kg_ar_per_kg_dry,
        "msw_ar_per_kg_dry": (1 - x) * kg_ar_per_kg_dry,
        "plastic_ar_per_kg_dry": x * kg_ar_per_kg_dry,
        "msw_raw_per_kg_dry": (1 - x) * kg_ar_per_kg_dry / msw_residual_share,
        "recovered": {k: v * (1 - x) * kg_ar_per_kg_dry / msw_residual_share for k, v in recovered.items()},
    }
    if p.get("reformer_slip_mode", 0) >= 1:
        hb, hf = p["hc_C_frac_raw_bio"], p["hc_C_frac_raw_fossil"]
        ref = hb if p["reformer_slip_mode"] >= 2 else hb * msw.bio_C + hf * (1 - msw.bio_C)
        k = (hb * feed.bio_C + hf * (1 - feed.bio_C)) / ref
        p = dict(p, ch4_C_frac=p["ch4_C_frac"] * k, tar_C_frac=p["tar_C_frac"] * k)
    gr = gz.run(feed, p)
    sr = sy.run(gr.gas, p)
    fshare = gr.gas_C_fossil_share
    nC_feed = feed.dry["C"] * 1000 / AM["C"]
    tail = sr["tail"]
    C_tail = tail["CO"] + tail["CH4"] + tail["CO2"] + tail["C_light"]
    C_flue = C_tail + sr["tar_C"] + gr.char_C
    C_fuels = sum(sr["fuels_C"].values())
    C_agr = sr["CO2_agr_mol"]
    fossil = {
        "fuels": C_fuels * fshare,
        "agr": C_agr * fshare,
        "flue": C_tail * fshare + sr["tar_C"] * fshare + gr.char_C_fossil,
    }
    biogenic = {
        "fuels": C_fuels * (1 - fshare),
        "agr": C_agr * (1 - fshare),
        "flue": C_flue - fossil["flue"],
    }
    res["carbon"] = {
        "feed": nC_feed,
        "fossil_feed": nC_feed * (1 - feed.bio_C),
        "fuels": C_fuels,
        "agr": C_agr,
        "flue": C_flue,
        "fossil": fossil,
        "biogenic": biogenic,
        "closure": nC_feed - (C_fuels + C_agr + C_flue),
    }
    if abs(res["carbon"]["closure"]) > 1e-9 * nC_feed:
        raise RuntimeError(f"carbon balance does not close: {res['carbon']['closure']:.3g} mol C per kg dry feed")
    T, Tc = gr.T_out, p["T_syngas_cooled"]
    q_cool = sum(n * (th.h_abs(s, T) - th.h_abs(s, Tc)) for s, n in gr.gas.items() if s in th.SHOMATE) / 1000
    lhv_tail = (tail["H2"] * LHV["H2"] + tail["CO"] * LHV["CO"] + tail["CH4"] * LHV["CH4"]) / 1000 + tail[
        "LHV_light_MJ"
    ]
    lhv_char = gr.char_C * 393.5 / 1000
    lhv_tar = sr["tar_C"] / 10 * 5054.0 / 1000
    q_boiler = p["boiler_eff"] * (lhv_tail + lhv_char + lhv_tar)
    q_ft = sr["q_ft_MJ"]
    gross = p["eta_HP"] * (q_cool + q_boiler) + p["eta_MP"] * q_ft
    water_ar = feed.moisture * kg_ar_per_kg_dry
    water_target = p["moisture_after_dryer"] / (1 - p["moisture_after_dryer"])
    q_dry = max(0.0, water_ar - water_target) * p["dry_heat_per_kg_water"]
    h_steam = (th.h_abs("H2O", p["T_steam"]) - (-285.83)) / 18.015
    q_steam = (gr.steam + sr["wgs_steam_mol"]) * 18.015 / 1000 * h_steam
    lp_penalty = p["eta_LP_penalty"] * (q_dry + q_steam)
    o2_kg = gr.O2 * 31.998 / 1000
    co2_agr_kg = C_agr * 44.009 / 1000
    demand = (
        o2_kg * p["asu_kwh_per_kg_O2"] * 3.6
        + sr["W_syngas_comp_MJ"]
        + co2_agr_kg * p["agr_kwh_per_kg_CO2"] * 3.6
        + (co2_agr_kg * p["co2_comp_kwh_per_kg"] * 3.6 if ccs else 0.0)
        + kg_ar_per_kg_dry / 1000 * p["shred_kwh_per_t"] * 3.6
        + p["bop_frac"] * gross
    )
    res["energy"] = {
        "q_cool": q_cool,
        "q_boiler": q_boiler,
        "q_ft": q_ft,
        "gross_power": gross,
        "lp_penalty": lp_penalty,
        "demand": demand,
        "net_power": gross - lp_penalty - demand,
        "feed_lhv_dry": feed.lhv_dry(),
        "O2_kg": o2_kg,
        "cge": gr.cge,
    }
    res["fuels_MJ"], res["fuels_kg"] = sr["fuels_MJ"], sr["fuels_kg"]
    res["fuels_C_share_jet"] = sr["fuels_C"]["jet"] / C_fuels
    res["H2_import_kg"] = sr["H2_import_mol"] * 2.016 / 1000
    res["syngas"] = gr.gas
    res["gasifier_steam_kg"] = gr.steam * 18.015 / 1000
    res["gasifier_imbalance_kJ"] = gr.energy_imbalance_kJ
    MW = {
        "H2": 2.016,
        "CO": 28.010,
        "CO2": 44.009,
        "H2O": 18.015,
        "CH4": 16.043,
        "N2": 28.014,
        "NH3": 17.031,
        "H2S": 34.08,
        "HCl": 36.46,
        "C10H8": 128.17,
    }
    res["raw_syngas_kg"] = sum(n * MW[k] for k, n in gr.gas.items()) / 1000
    C_gas = sum(gr.gas[k] for k in ("CO", "CO2", "CH4")) + 10 * gr.gas["C10H8"]
    res["hc_C_frac_raw"] = p["hc_C_frac_raw_bio"] * (1 - fshare) + p["hc_C_frac_raw_fossil"] * fshare
    res["hc_C_raw_mol"] = res["hc_C_frac_raw"] * C_gas
    res["H2_CO_raw"] = gr.gas["H2"] / gr.gas["CO"]
    res["wgs_shift_mol"] = sr["wgs_shift_mol"]
    res["ft_CO_conv_eff"] = sr["ft_CO_conv_eff"]
    res["Cl_kg"] = sr["HCl_scrubbed"] * AM["Cl"] / 1000
    res["S_kg"] = sr["H2S_removed"] * AM["S"] / 1000
    res["co2_agr_kg"] = co2_agr_kg
    res["carbon_eff_liquids"] = C_fuels / nC_feed
    return res
