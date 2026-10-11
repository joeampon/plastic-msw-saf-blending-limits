from __future__ import annotations
import math
from .constants import ATOMIC_MASS as AM, R
from .feedstock import Feed

N_MAX = 120


def alkane_mass(n):
    return n * AM["C"] + (2 * n + 2) * AM["H"]


def alkane_lhv_mj_per_kg(n):
    m = alkane_mass(n)
    f = Feed(
        f"C{n}",
        {"C": n * AM["C"] / m, "H": (2 * n + 2) * AM["H"] / m, "O": 0, "N": 0, "S": 0, "Cl": 0, "ash": 0},
        0.0,
        0.0,
    )
    return f.lhv_dry()


def asf_carbon_weights(alpha):
    w = {n: n * alpha ** (n - 1) for n in range(2, N_MAX + 1)}
    s = sum(w.values())
    return {n: v / s for n, v in w.items()}


def run(g: dict, p: dict) -> dict:
    out = {}
    out["HCl_scrubbed"] = g["HCl"]
    out["NH3_scrubbed"] = g["NH3"]
    tar_C = 10 * g["C10H8"]
    gas = {k: g[k] for k in ("H2", "CO", "CO2", "CH4", "N2", "H2S")}
    n_dry = sum(gas.values())
    W_comp = n_dry * R * 313.15 * math.log(p["P_FT"] / p["P_gasifier"]) / p["compressor_eff"] / 1e6
    out["W_syngas_comp_MJ"] = W_comp
    r = p["H2_CO_target"]
    d = max(0.0, (r * gas["CO"] - gas["H2"]) / (1 + r))
    gas["CO"] -= d
    gas["CO2"] += d
    gas["H2"] += d
    out["wgs_shift_mol"] = d
    out["wgs_steam_mol"] = 2.0 * d
    co2_agr = gas["CO2"] * p["agr_CO2_removal"]
    gas["CO2"] -= co2_agr
    out["H2S_removed"] = gas.pop("H2S")
    out["CO2_agr_mol"] = co2_agr
    w = asf_carbon_weights(p["ft_alpha"])
    s1 = p["ft_CH4_sel"]
    h2_per_co = 3 * s1 + (1 - s1) * sum(w[n] * (2 * n + 1) / n for n in w)
    X = min(p["ft_CO_conv"], gas["H2"] * p["ft_H2_conv_max"] / (gas["CO"] * h2_per_co))
    co_conv = X * gas["CO"]
    out["ft_CO_conv_eff"] = X
    ft_ch4 = s1 * co_conv
    mol = {n: (1 - s1) * co_conv * w[n] / n for n in w}
    h2_used = 3 * ft_ch4 + sum((2 * n + 1) * m for n, m in mol.items())
    out["ft_water_mol"] = co_conv
    lhv_in = co_conv * 282.98 + h2_used * 241.83
    lhv_out = ft_ch4 * 802.3 + sum(m * alkane_mass(n) / 1000 * alkane_lhv_mj_per_kg(n) * 1000 for n, m in mol.items())
    out["q_ft_MJ"] = (lhv_in - lhv_out) / 1000
    out["ft_CH2_mol"] = co_conv - ft_ch4
    tail = {
        "H2": gas["H2"] - h2_used,
        "CO": gas["CO"] - co_conv,
        "CH4": gas["CH4"] + ft_ch4,
        "CO2": gas["CO2"],
        "N2": gas["N2"],
    }
    syn_C = sum(m * n for n, m in mol.items() if n >= 3)
    syn_H = sum(m * (2 * n + 2) for n, m in mol.items() if n >= 3)
    light_C = sum(m * n for n, m in mol.items() if n < 3)
    light_LHV = sum(m * alkane_mass(n) / 1000 * alkane_lhv_mj_per_kg(n) for n, m in mol.items() if n < 3)
    total_C = ft_ch4 + light_C + syn_C
    rep = {"jet": 12, "naphtha": 8, "diesel": 16, "gas": 3, "loss": 10}
    split = {
        "jet": p["ref_jet"],
        "naphtha": p["ref_gasoline"],
        "diesel": p["ref_diesel"],
        "gas": p["ref_lpg_fuelgas"],
        "loss": p["ref_unrecovered"],
    }
    ssum = sum(split.values())
    liq_keys = ("jet", "naphtha", "diesel")
    f_liq = sum(split[k] for k in liq_keys) / ssum
    C_loss = total_C * split["loss"] / ssum
    C_liq = min(total_C * f_liq, syn_C - C_loss)
    C_gas_ref = syn_C - C_liq - C_loss
    out["ref_light_basis"] = {
        "total_C": total_C,
        "ft_C1C2": ft_ch4 + light_C,
        "liquids": C_liq,
        "refinery_gas": C_gas_ref,
        "loss": C_loss,
    }
    targets = {k: C_liq * split[k] / sum(split[j] for j in liq_keys) for k in liq_keys}
    targets["gas"], targets["loss"] = C_gas_ref, C_loss
    kg = {}
    C = {}
    mj = {}
    H_prod = 0.0
    for c, Cc in targets.items():
        nmol = Cc / rep[c]
        C[c] = Cc
        kg[c] = nmol * alkane_mass(rep[c]) / 1000
        mj[c] = kg[c] * alkane_lhv_mj_per_kg(rep[c])
        H_prod += nmol * (2 * rep[c] + 2)
    h2_hc = (H_prod - syn_H) / 2
    out["refinery_H2_mol"] = h2_hc
    tail["H2"] -= h2_hc
    out["H2_import_mol"] = max(0.0, -tail["H2"])
    tail["H2"] = max(0.0, tail["H2"])
    tail["C_light"] = light_C + C.pop("gas") + C.pop("loss")
    tail["LHV_light_MJ"] = light_LHV + mj.pop("gas") + mj.pop("loss")
    kg.pop("gas")
    kg.pop("loss")
    out["fuels_kg"], out["fuels_C"], out["fuels_MJ"] = kg, C, mj
    out["tail"] = tail
    out["tar_C"] = tar_C
    return out
