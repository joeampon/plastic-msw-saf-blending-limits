from __future__ import annotations
from dataclasses import dataclass
from scipy.optimize import brentq
from .constants import ATOMIC_MASS as AM
from . import thermo as th

MINOR = {"NH3": (-45.90, 45.0), "H2S": (-20.50, 40.0), "HCl": (-92.31, 31.0), "C10H8": (150.6, 230.0)}
CP_CHAR = 18.0
CP_ASH_KG = 1.0
DFH_CO2, DFH_H2O_L, DFH_SO2 = -393.522, -285.83, -296.84


def species_h(sp: str, T: float) -> float:
    if sp in th.SHOMATE:
        return th.h_abs(sp, T)
    h0, cp = MINOR[sp]
    return h0 + cp * (T - 298.15) / 1000.0


def feed_dfh_per_kg_dry(feed) -> float:
    d = feed.dry
    prod = (
        d["C"] * 1000 / AM["C"] * DFH_CO2
        + d["H"] * 1000 / (2 * AM["H"]) * DFH_H2O_L
        + d["S"] * 1000 / AM["S"] * DFH_SO2
    )
    return prod + feed.hhv_dry() * 1000.0


@dataclass
class GasifierResult:
    gas: dict
    char_C: float
    char_C_fossil: float
    gas_C_fossil_share: float
    O2: float
    N2_from_O2: float
    steam: float
    T_out: float
    cge: float


LHV_MOLAR = {"H2": 241.83, "CO": 282.98, "CH4": 802.3}


def run(feed, p, O2_fixed: float | None = None) -> GasifierResult:
    d = feed.dry
    nC = d["C"] * 1000 / AM["C"]
    nH = d["H"] * 1000 / AM["H"]
    nO = d["O"] * 1000 / AM["O"]
    nN = d["N"] * 1000 / AM["N"]
    nS = d["S"] * 1000 / AM["S"]
    nCl = d["Cl"] * 1000 / AM["Cl"]
    m_dry = 1.0
    w_target = p["moisture_after_dryer"] / (1 - p["moisture_after_dryer"])
    w_feed = feed.moisture / (1 - feed.moisture)
    water_feed = min(w_feed, w_target) * m_dry * 1000 / 18.015
    steam_spec = p["steam_to_dry_feed"] * 1000 / 18.015
    steam = max(steam_spec, p.get("min_steam_to_C", 0.0) * d["C"] * 1000 / AM["C"] - water_feed)
    T = p["T_gasifier_out"]
    Teq = T + p["wgs_approach"]
    K = th.k_eq(th.WGS, Teq)

    C_bio, C_fos = nC * feed.bio_C, nC * (1 - feed.bio_C)
    char_bio = C_bio * p["char_C_frac_bio"]
    char_fos = C_fos * p["char_C_frac_fossil"]
    char_C = char_bio + char_fos
    C_gas = nC - char_C
    fossil_share_gas = (C_fos - char_fos) / C_gas
    n_ch4 = p["ch4_C_frac"] * C_gas
    n_tar = p["tar_C_frac"] * C_gas / 10.0
    C_r = C_gas - n_ch4 - 10 * n_tar
    n_nh3 = p["N_to_NH3"] * nN
    n_n2_fuel = (nN - n_nh3) / 2
    H_r = nH + 2 * water_feed + 2 * steam - 4 * n_ch4 - 8 * n_tar - 3 * n_nh3 - 2 * nS - nCl
    Hh = H_r / 2.0
    y = p["O2_purity"]

    def composition(nO2):
        O_r = nO + water_feed + steam + 2 * nO2
        lo = max(0.0, -(Hh - O_r + C_r)) + 1e-12
        hi = min(C_r, O_r - C_r) - 1e-12
        if hi <= lo:
            raise ValueError("infeasible oxygen balance")
        f = lambda a: a * (Hh - O_r + C_r + a) - K * (C_r - a) * (O_r - C_r - a)
        a = brentq(f, lo, hi, xtol=1e-14)
        co2, co = a, C_r - a
        h2o = O_r - C_r - a
        h2 = Hh - h2o
        return {
            "H2": h2,
            "CO": co,
            "CO2": co2,
            "H2O": h2o,
            "CH4": n_ch4,
            "N2": n_n2_fuel + nO2 * (1 - y) / y,
            "NH3": n_nh3,
            "H2S": nS,
            "HCl": nCl,
            "C10H8": n_tar,
        }

    h_in_fixed = feed_dfh_per_kg_dry(feed) + water_feed * DFH_H2O_L + steam * th.h_abs("H2O", p["T_steam"])
    q_loss = p["heat_loss_frac"] * feed.lhv_dry() * 1000.0
    ash_kg = d["ash"]

    def residual(nO2):
        g = composition(nO2)
        h_out = sum(n * species_h(s, T) for s, n in g.items())
        h_out += char_C * CP_CHAR * (T - 298.15) / 1000 + ash_kg * CP_ASH_KG * (T - 298.15)
        h_in = h_in_fixed
        return h_in - h_out - q_loss

    O2_hi = (C_r + Hh) / 2
    O_fixed = nO + water_feed + steam
    lo = max(1e-6, (C_r - O_fixed) / 2 + 1e-6 * C_r)
    hi = O2_hi
    for _ in range(60):
        try:
            composition(hi)
            break
        except ValueError:
            hi *= 0.95
    if O2_fixed is None:
        for _it in range(200):
            if residual(lo) < 0:
                break
            steam *= 1.05
            O_fixed = nO + water_feed + steam
            H_r = nH + 2 * water_feed + 2 * steam - 4 * n_ch4 - 8 * n_tar - 3 * n_nh3 - 2 * nS - nCl
            Hh = H_r / 2.0
            h_in_fixed = feed_dfh_per_kg_dry(feed) + water_feed * DFH_H2O_L + steam * th.h_abs("H2O", p["T_steam"])
            lo = max(1e-6, (C_r - O_fixed) / 2 + 1e-6 * C_r)
            hi = (C_r + Hh) / 2
            for _ in range(60):
                try:
                    composition(hi)
                    break
                except ValueError:
                    hi *= 0.95
        else:
            raise RuntimeError("steam moderation did not close the energy balance")
    nO2 = O2_fixed if O2_fixed is not None else brentq(residual, lo, hi, xtol=1e-10)
    imbalance_kJ = residual(nO2)
    g = composition(nO2)
    cge = sum(g[s] * LHV_MOLAR[s] for s in LHV_MOLAR) / (feed.lhv_dry() * 1000)
    res = GasifierResult(g, char_C, char_fos, fossil_share_gas, nO2, nO2 * (1 - y) / y, steam, T, cge)
    res.energy_imbalance_kJ = imbalance_kJ
    res.water_feed = water_feed
    return res
