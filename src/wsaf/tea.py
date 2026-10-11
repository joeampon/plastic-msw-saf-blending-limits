from __future__ import annotations
import numpy as np
from scipy.optimize import brentq
from . import params

MACRS7 = [0.1429, 0.2449, 0.1749, 0.1249, 0.0893, 0.0892, 0.0893, 0.0446]
MACRS20 = [
    0.0375,
    0.07219,
    0.06677,
    0.06177,
    0.05713,
    0.05285,
    0.04888,
    0.04522,
    0.04462,
    0.04461,
    0.04462,
    0.04461,
    0.04462,
    0.04461,
    0.04462,
    0.04461,
    0.04462,
    0.04461,
    0.04462,
    0.04461,
    0.02231,
]
CONSTR = [0.08, 0.60, 0.32]


def load_tea_params(overrides=None):
    p = {}
    for r in params.load("tea"):
        p[r["name"]] = float(r["value"])
        params.note_use("tea", r, "name")
    if overrides:
        p.update(overrides)
    return p


def capital(r: dict, tp: dict) -> dict:
    D = tp["plant_dry_tpd"]
    ex = tp["scale_exp"]
    c07, c15 = tp["cepci_ratio_2007_to_2023"], tp["cepci_ratio_2015_to_2023"]
    e = r["energy"]
    sc = lambda cost, ref, size: cost * (max(size, 1e-9) / ref) ** ex
    wet_tpd = D * r["kg_ar_per_kg_dry"]
    lhv_MW = e["feed_lhv_dry"] * D * 1000 / 86400
    syn_tpd = r["raw_syngas_kg"] * D
    liq_MW = sum(r["fuels_MJ"].values()) * D * 1000 / 86400
    gross_MW = e["gross_power"] * D * 1000 / 86400
    o2_tpd = e["O2_kg"] * D
    co2_tpd = r["co2_agr_kg"] * D
    hcl_tpd = r["Cl_kg"] * 36.46 / 35.45 * D
    rs = tp["reformer_share_A400"]
    load = r["hc_C_frac_raw"] / tp["ref_hc_C_frac_raw"]
    area = {
        "mrf": sc(tp["cap_mrf"], 2500, D * r["msw_raw_per_kg_dry"]) * c15 if r["msw_raw_per_kg_dry"] > 0 else 0.0,
        "A100_preprocessing": sc(tp["cap_A100_preprocessing"], 2667, wet_tpd) * c07,
        "A200_gasification": sc(tp["cap_A200_gasification"], 395, lhv_MW) * c07,
        "A300_cleaning_agr": sc(tp["cap_A300_cleaning_agr"], 2930, syn_tpd) * c07,
        "A400_synthesis": (
            sc(tp["cap_A400_synthesis"] * (1 - rs), 2930, syn_tpd)
            + sc(tp["cap_A400_synthesis"] * rs, 2930, syn_tpd * load)
        )
        * c07,
        "A500_hydroprocessing": sc(tp["cap_A500_hydroprocessing"], 145, liq_MW) * c07,
        "A600_power": sc(tp["cap_A600_power"], 31.4, gross_MW) * c07,
        "A700_asu": sc(tp["cap_A700_asu"], 569, o2_tpd) * c07,
        "chlorine": sc(tp["cap_chlorine"], 10, max(hcl_tpd, 1e-6)),
        "co2_compression": sc(tp["cap_co2_compression"], 2000, co2_tpd) if r["ccs"] else 0.0,
    }
    area["balance_of_plant"] = tp["bop_frac_of_installed"] * sum(area.values())
    return area


def annual_flows(r: dict, tp: dict) -> dict:
    kg_yr = tp["plant_dry_tpd"] * 1000 * 365 * tp["online_frac"]
    mj = r["fuels_MJ"]
    liq = sum(mj.values())
    e = r["energy"]
    hcl_kg = r["Cl_kg"] * 36.46 / 35.45
    cost = {
        "tipping_fee": tp["tipping_fee"] * r["msw_raw_per_kg_dry"] / 1000,
        "mrf_opex": tp["mrf_opex"] * r["msw_raw_per_kg_dry"] / 1000,
        "plastic": tp["plastic_price"] * r["plastic_ar_per_kg_dry"] / 1000,
        "metal_credit": -tp["metal_credit"] * r["recovered"].get("metal", 0.0) / 1000,
        "ash": tp["ash_disposal"] * r["feed"].dry["ash"] / 1000,
        "glass_disposal": tp.get("glass_disposal_fee", -tp["tipping_fee"]) * r["recovered"].get("glass", 0.0) / 1000,
        "naoh": tp["naoh_price"] * 1.10 * hcl_kg,
        "catalyst_other": (tp["ft_catalyst"] + tp["other_varopex"]) * liq / 1000,
        "hydroprocessing": tp["hydroprocessing_opex"]
        * tp["cepci_ratio_2007_to_2023"]
        * sum(r["fuels_kg"].values())
        / 0.77
        / 159.0,
        "electricity": -(tp["elec_price_export"] if e["net_power"] > 0 else tp["elec_price_import"])
        * e["net_power"]
        / 3.6,
        "ccs_ts": tp["ccs_ts_cost"] * r["co2_agr_kg"] / 1000 if r["ccs"] else 0.0,
        "diesel_credit": -tp["diesel_price"] * mj["diesel"] / 1000,
        "naphtha_credit": -tp["naphtha_price"] * mj["naphtha"] / 1000,
    }
    return {k: v * kg_yr / 1e6 for k, v in cost.items()}, mj["jet"] * kg_yr / 1e3


def mfsp(r: dict, tp: dict) -> dict:
    area = capital(r, tp)
    installed = sum(area.values())
    fci = installed * (1 + tp["ic_frac_of_tic"]) * (1 + tp["contingency"])
    wc = tp["working_capital"] * fci
    var, jet_gj = annual_flows(r, tp)
    fixed = tp["labor"] + (tp["maintenance"] + tp["insurance_tax"]) * installed
    opex = sum(var.values()) + fixed
    L, irr, tax = int(tp["life_yr"]), tp["irr"], tp["tax_rate"]
    loan = fci * (1 - tp["equity_frac"])
    n = int(tp["loan_term"])
    pay = loan * tp["loan_rate"] / (1 - (1 + tp["loan_rate"]) ** -n)

    power_share = area["A600_power"] / installed
    drawn = np.cumsum([loan * f for f in CONSTR])
    cons = [
        -fci * tp["equity_frac"] * f - (drawn[i] - loan * CONSTR[i] / 2) * tp["loan_rate"] for i, f in enumerate(CONSTR)
    ]

    def npv(price):
        cf = list(cons)
        cf[-1] -= wc
        bal = loan
        for y in range(1, L + 1):
            rev = price * jet_gj / 1e6
            interest = bal * tp["loan_rate"] if y <= n else 0.0
            principal = (pay - interest) if y <= n else 0.0
            bal -= principal
            dep = fci * (1 - power_share) * (MACRS7[y - 1] if y <= len(MACRS7) else 0.0) + fci * power_share * (
                MACRS20[y - 1] if y <= len(MACRS20) else 0.0
            )
            taxable = rev - opex - interest - dep
            t = tax * taxable
            cf.append(rev - opex - interest - principal - t + (wc if y == L else 0.0))
        return sum(c / (1 + irr) ** i for i, c in enumerate(cf))

    p_gj = brentq(npv, -500, 2000)
    return {
        "MFSP_USD_GJ": p_gj,
        "MFSP_USD_gal": p_gj * tp["jet_MJ_per_gal"] / 1000,
        "installed_MUSD": installed,
        "FCI_MUSD": fci,
        "TCI_MUSD": fci + wc,
        "opex_MUSD_yr": opex,
        "var": var,
        "fixed": fixed,
        "area": area,
        "jet_GJ_yr": jet_gj,
    }
