import sys, math, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import triang
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wsaf import plant, lca, tea, policy, gasifier as gz, thermo as th, landfill as lf, feedstock as fs, synthesis as sy
from wsaf import uncertainty as uq, envelope as ev
from wsaf.constants import ATOMIC_MASS as AM, H2O_VAP_25C
from common import require

fs.set_overrides({})
p, lp, tp = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()
MCO2, MC, MCH4 = 0.044009, 12.011, 16.04
FAIL, NCHK = [], [0]


def chk(eq, what, mine, model, tol=1e-6):
    NCHK[0] += 1
    ok = abs(mine - model) <= tol * max(1.0, abs(model))
    if not ok:
        FAIL.append(f"({eq}) {what}: equation {mine:.8g} vs model {model:.8g}")
    return ok


CASES = [
    (a, x, c)
    for a in ("us_residual_2018", "us_residual_2018_14C", "waw3_LIC")
    for x in (0.0, 0.2, 0.4)
    for c in (False, True)
]
R = {k: plant.run_case(k[0], "us_residual_2018", k[1], k[2], p) for k in CASES}

for r in list(R.values())[:4]:
    f = r["feed"]
    d = {e: 100 * f.dry.get(e, 0.0) for e in ("C", "H", "S", "O", "N", "ash")}
    hhv = 0.3491 * d["C"] + 1.1783 * d["H"] + 0.1005 * d["S"] - 0.1034 * d["O"] - 0.0151 * d["N"] - 0.0211 * d["ash"]
    lhv = hhv - H2O_VAP_25C * (2 * AM["H"] + AM["O"]) / (2 * AM["H"]) * d["H"] / 100
    w = f.moisture
    chk(1, "HHV", hhv, f.hhv_dry())
    chk(1, "LHV", lhv, f.lhv_dry())
    chk(1, "LHV_ar", (1 - w) * lhv - H2O_VAP_25C * w, f.lhv_ar())

for r in list(R.values())[:6]:
    feed = r["feed"]
    g = gz.run(feed, p)
    n = g.gas
    d = feed.dry
    nC, nH, nO = d["C"] * 1000 / AM["C"], d["H"] * 1000 / AM["H"], d["O"] * 1000 / AM["O"]
    b = feed.bio_C
    nchar = nC * b * p["char_C_frac_bio"] + nC * (1 - b) * p["char_C_frac_fossil"]
    Cg = nC - nchar
    Cr = Cg * (1 - p["ch4_C_frac"] - p["tar_C_frac"])
    chk(2, "C_r = n_CO + n_CO2", Cr, n["CO"] + n["CO2"])
    nw = g.water_feed
    Or = nO + nw + g.steam + 2 * g.O2
    chk(2, "O balance", Or, n["CO"] + 2 * n["CO2"] + n["H2O"])
    K = th.k_eq(th.WGS, p["T_gasifier_out"] + p["wgs_approach"])
    chk(2, "shift equilibrium", K, n["CO2"] * n["H2"] / (n["CO"] * n["H2O"]), 1e-7)
    Hr = nH + 2 * nw + 2 * g.steam - 4 * n["CH4"] - 8 * n["C10H8"] - 3 * n["NH3"] - 2 * n["H2S"] - n["HCl"]
    chk(2, "H balance", Hr / 2, n["H2"] + n["H2O"])
    dfh = (
        nC * -393.522
        + d["H"] * 1000 / (2 * AM["H"]) * -285.83
        + d["S"] * 1000 / AM["S"] * -296.84
        + feed.hhv_dry() * 1000
    )
    hin = dfh + nw * -285.83 + g.steam * th.h_abs("H2O", p["T_steam"])
    T = p["T_gasifier_out"]
    hout = (
        sum(v * gz.species_h(s, T) for s, v in n.items())
        + nchar * gz.CP_CHAR * (T - 298.15) / 1000
        + d["ash"] * gz.CP_ASH_KG * (T - 298.15)
    )
    chk(3, "energy balance closes (kJ)", hin - hout - p["heat_loss_frac"] * feed.lhv_dry() * 1000, 0.0, 1e-6)
    ns = max(p["steam_to_dry_feed"] * 1000 / 18.015, p["min_steam_to_C"] * nC - nw)
    NCHK[0] += 1
    if not (g.steam >= ns * (1 - 1e-9)):
        FAIL.append(f"(4) steam below the rule: {g.steam} < {ns}")
    if abs(g.steam - ns) > 1e-9 * ns:
        steps = math.log(g.steam / ns) / math.log(1.05)
        chk(4, "steam raised in whole 5% steps", steps, round(steps), 1e-6)

for r in list(R.values())[:4]:
    g = gz.run(r["feed"], p)
    sr = sy.run(g.gas, p)
    rr = p["H2_CO_target"]
    delta = max(0.0, (rr * g.gas["CO"] - g.gas["H2"]) / (1 + rr))
    chk(5, "shift delta", delta, sr["wgs_shift_mol"])
    al = p["ft_alpha"]
    den = sum(m * al ** (m - 1) for m in range(2, 121))
    w = {nn: nn * al ** (nn - 1) / den for nn in range(2, 121)}
    s1 = p["ft_CH4_sel"]
    h = 3 * s1 + (1 - s1) * sum(w[nn] * (2 * nn + 1) / nn for nn in w)
    CO = g.gas["CO"] - delta
    H2 = g.gas["H2"] + delta
    X = min(p["ft_CO_conv"], p["ft_H2_conv_max"] * H2 / (h * CO))
    chk(5, "FT CO conversion", X, sr["ft_CO_conv_eff"])

for r in R.values():
    feed = r["feed"]
    g = gz.run(feed, p)
    sr = sy.run(g.gas, p)
    c = r["carbon"]
    nC = feed.dry["C"] * 1000 / AM["C"]
    b = feed.bio_C
    Cg = nC - (nC * b * p["char_C_frac_bio"] + nC * (1 - b) * p["char_C_frac_fossil"])
    phi = (1 - b) * nC * (1 - p["char_C_frac_fossil"]) / Cg
    chk(6, "fossil fuel C", phi * c["fuels"], c["fossil"]["fuels"])
    chk(6, "fossil AGR C", phi * c["agr"], c["fossil"]["agr"])
    t = sr["tail"]
    Ctail = t["CO"] + t["CH4"] + t["CO2"] + t["C_light"]
    chk(6, "fossil flue C", phi * (Ctail + sr["tar_C"]) + p["char_C_frac_fossil"] * (1 - b) * nC, c["fossil"]["flue"])
    chk(6, "carbon closure", c["fuels"] + c["agr"] + c["flue"], nC, 1e-9)
    e = r["energy"]
    W = p["eta_HP"] * (e["q_cool"] + e["q_boiler"]) + p["eta_MP"] * e["q_ft"] - e["lp_penalty"] - e["demand"]
    chk(7, "net power", W, e["net_power"])


def landfill_mu(arch, lp):
    comp = fs.archetype(arch)
    tot = sum(comp.values())
    table = lf.doc_table()
    clim, coll = lf.regime(lp)
    em = cap = ST = 0.0
    for k, w in comp.items():
        if w <= 0:
            continue
        f = fs.plastic_mix("us_residual_2018") if k == "plastic" else fs.component_feed(k)
        x = w / tot * (1 - f.moisture)
        cb = x * f.dry["C"] * f.bio_C if k != "plastic" else 0.0
        if k not in table:
            continue
        doc, docf, cat = table[k]
        Dk = min(x * doc, cb) * min(1.0, lp["lf_docf_scale"] * docf)
        ST += min(x * doc, cb) - Dk
        Gk = Dk * lp["lf_MCF"] * lp["lf_F"] * MCH4 / MC
        eta = min(0.99, lp["lf_capture"] * lf.lfgce(cat, clim, coll))
        em += Gk * (1 - eta) * (1 - lp["lf_OX"])
        cap += Gk * eta
    return em, cap, MCO2 * 1000 / MC * ST


def E_LF(r, scope):
    mM, mP = r["msw_raw_per_kg_dry"], r["plastic_ar_per_kg_dry"]
    em, cap, st = landfill_mu(r["archetype"], lp)
    out = 0.0
    if scope in ("both", "msw"):
        out += mM * (
            lp["msw_collection"] / 1000
            + lp["gwp_ch4_bio"] * em
            - cap * 50.0 * lp["lf_capture_energy_eff"] / 3.6 * lp["grid_EF"]
            - lp.get("lf_count_storage", 1.0) * st
            + lp["lf_operation"] / 1000
        )
    if scope in ("both", "plastic"):
        out += mP * (lp["msw_collection"] / 1000 + lp["lf_operation"] / 1000)
    return out


def E_WtE(r, scope):
    out = 0.0
    for j, mraw, mar, f, ec in (
        ("msw", r["msw_raw_per_kg_dry"], r["msw_ar_per_kg_dry"], r["msw_feed"], lp["msw_collection"]),
        ("plastic", r["plastic_ar_per_kg_dry"], r["plastic_ar_per_kg_dry"], r["plastic_feed"], lp["msw_collection"]),
    ):
        if scope not in ("both", j):
            continue
        out += mraw * ec / 1000
        if j == "plastic" and mar <= 0:
            continue
        out += (
            mar * (1 - f.moisture) * f.dry["C"] * (1 - f.bio_C) * (1 - lp["wte_bottom_ash_C"]) * MCO2 * 1000 / MC
            - mar * f.lhv_ar() * lp["wte_net_elec_eff"] / 3.6 * lp["grid_EF"]
        )
    return out


def E_cf(r, cf):
    if cf == "none":
        return 0.0
    if cf == "landfill":
        return E_LF(r, "both")
    if cf == "incineration":
        return E_WtE(r, "both")
    wM = lp["us_msw_fate_landfill"] / (lp["us_msw_fate_landfill"] + lp["us_msw_fate_wte"])
    wP = lp["us_plastic_fate_landfill"] / (lp["us_plastic_fate_landfill"] + lp["us_plastic_fate_wte"])
    return wM * E_LF(r, "msw") + (1 - wM) * E_WtE(r, "msw") + wP * E_LF(r, "plastic") + (1 - wP) * E_WtE(r, "plastic")


def CI(r, cf):
    c = r["carbon"]
    Ejet = r["fuels_MJ"]["jet"]
    Eliq = sum(r["fuels_MJ"].values())
    if r["ccs"]:
        eagr = -MCO2 * c["biogenic"]["agr"] + MCO2 * c["agr"] * lp["ccs_transport_storage"] / 1000
    else:
        eagr = MCO2 * c["fossil"]["agr"]
    s = (
        eagr
        + MCO2 * c["fossil"]["flue"]
        + r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000
        + r["plastic_ar_per_kg_dry"] * lp["mpw_collection_sorting"] / 1000
        + Eliq * lp["chemicals_catalysts"] / 1000
        + r["feed"].dry["ash"] * lp["ash_landfill"] / 1000
        - r["energy"]["net_power"] / 3.6 * lp["grid_EF"]
        + r["H2_import_kg"] * lp["h2_import_EF"]
        - E_cf(r, cf)
    )
    ecomb = MCO2 * c["fossil"]["fuels"]
    return 1e3 / Ejet * (Ejet / Eliq * s + r["fuels_C_share_jet"] * ecomb) + lp["fuel_td"]


for k, r in R.items():
    NCHK[0] += 1
    if r["H2_import_kg"] != 0:
        FAIL.append(f"(9) hydrogen import is non-zero in {k}; the Methods say no case requires it")
    for cf in ("none", "landfill", "incineration", "us_mix"):
        chk("8-12", f"CI {cf} {k}", CI(r, cf), lca.carbon_intensity(r, lp, cf)["CI"], 1e-9)
wM = lp["us_msw_fate_landfill"] / (lp["us_msw_fate_landfill"] + lp["us_msw_fate_wte"])
wP = lp["us_plastic_fate_landfill"] / (lp["us_plastic_fate_landfill"] + lp["us_plastic_fate_wte"])
chk(12, "omega MSW printed as 0.81", round(wM, 2), 0.81)
chk(12, "omega plastic printed as 0.83", round(wP, 2), 0.83)


def corsia(r, cf, method, bio):
    c, e = r["carbon"], r["energy"]
    Ejet, Eliq = r["fuels_MJ"]["jet"], sum(r["fuels_MJ"].values())
    Wexp = max(e["net_power"], 0.0)
    prod = Eliq + Wexp
    b = r["feed"].bio_C
    if method == "default":
        I = 5.2 + 170.5 * (1 - b)
    else:
        s = (
            (0.0 if r["ccs"] else MCO2 * c["fossil"]["agr"])
            + MCO2 * c["fossil"]["flue"]
            + (MCO2 * c["agr"] * lp["ccs_transport_storage"] / 1000 if r["ccs"] else 0.0)
            - (MCO2 * c["biogenic"]["agr"] if (r["ccs"] and bio) else 0.0)
            + r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000
            + r["plastic_ar_per_kg_dry"] * lp["mpw_collection_sorting"] / 1000
            + Eliq * lp["chemicals_catalysts"] / 1000
            + r["H2_import_kg"] * lp["h2_import_EF"]
            + r["feed"].dry["ash"] * lp["ash_landfill"] / 1000
            + (-e["net_power"] / 3.6 * lp["grid_EF"] if e["net_power"] < 0 else 0.0)
        )
        I = 1e3 * (s / prod + r["fuels_C_share_jet"] * MCO2 * c["fossil"]["fuels"] / Ejet) + lp["fuel_td"]
    LEC = 0.0
    if cf in ("landfill", "us_mix"):
        comp = fs.archetype(r["archetype"])
        dry = {}
        for k, w in comp.items():
            if w > 0:
                f = fs.plastic_mix("us_residual_2018") if k == "plastic" else fs.component_feed(k)
                dry[k] = w * (1 - f.moisture)
        Wk = {k: v / sum(dry.values()) for k, v in dry.items()}
        dry_per_wet = sum(dry.values()) / sum(comp.values())
        clim, coll = lf.regime(lp)
        CH4n = CO2s = qcap = 0.0
        for k, (doc, docf, cat) in lf.doc_table().items():
            if k not in Wk:
                continue
            fk = fs.component_feed(k)
            doc = min(doc, fk.dry["C"] * fk.bio_C)
            q = Wk[k] * doc * docf * lp["lf_F"] * 1.0 * 16 / 12
            eta = lf.lfgce(cat, clim, coll)
            CH4n += q * (1 - eta) * (1 - lp["lf_OX"])
            qcap += q * eta
            CO2s += Wk[k] * doc * (1 - docf) * 44 / 12
        Eel = 13.9 * lp["lf_capture_energy_eff"] * lp["grid_EF"] * qcap
        sLF = 1.0 if cf == "landfill" else wM
        LEC = (
            1e3
            * sLF
            * r["msw_raw_per_kg_dry"]
            * dry_per_wet
            * max(0.0, lp["gwp_ch4_bio"] * CH4n - 44 / 16 * CH4n - CO2s - Eel)
            / prod
        )
    return max(0.0, I - LEC), LEC


for k, r in R.items():
    for cf in ("none", "landfill", "us_mix"):
        for m in ("default", "actual"):
            for bio in (False, True):
                mine, lec = corsia(r, cf, m, bio)
                mod = policy.corsia(r, lp, cf, m, ccs_bio_credit=bio)
                chk("13-14", f"CORSIA {m} {cf} bio={bio} {k}", mine, mod["LCEF"], 1e-9)
                chk(14, f"LEC {cf} {k}", lec, mod["LEC"], 1e-9)


def lhv_dry(d):
    c = {e: 100 * d.get(e, 0.0) for e in ("C", "H", "S", "O", "N", "ash")}
    hhv = 0.3491 * c["C"] + 1.1783 * c["H"] + 0.1005 * c["S"] - 0.1034 * c["O"] - 0.0151 * c["N"] - 0.0211 * c["ash"]
    return hhv - H2O_VAP_25C * (2 * AM["H"] + AM["O"]) / (2 * AM["H"]) * c["H"] / 100


def s_b(r):
    comp = dict(fs.archetype(r["archetype"]))
    comp["metal"] *= 1 - p["mrf_recovery_metal"]
    comp["glass"] *= 1 - p["mrf_recovery_glass"]
    feeds = {
        k: (fs.plastic_mix(plant.MSW_PLASTIC_MIX) if k == "plastic" else fs.component_feed(k))
        for k, w in comp.items()
        if w > 0
    }
    dry = {k: comp[k] * (1 - f.moisture) for k, f in feeds.items()}
    msw_dry = r["msw_ar_per_kg_dry"] * (1 - r["msw_feed"].moisture)
    E = {k: msw_dry * dry[k] / sum(dry.values()) * max(0.0, lhv_dry(feeds[k].dry)) for k in feeds}
    b = {k: feeds[k].bio_C for k in feeds}
    pl = r["plastic_feed"]
    E["added plastic"] = r["plastic_ar_per_kg_dry"] * (1 - pl.moisture) * max(0.0, lhv_dry(pl.dry))
    b["added plastic"] = pl.bio_C
    return sum(E[k] * b[k] for k in E) / sum(E.values())


def eu(r, cf):
    c, e = r["carbon"], r["energy"]
    Ejet, Eliq = r["fuels_MJ"]["jet"], sum(r["fuels_MJ"].values())
    prod = Eliq + max(e["net_power"], 0.0)
    ecom = (
        (MCO2 * c["agr"] * lp["ccs_transport_storage"] / 1000 if r["ccs"] else 0.0)
        + r["msw_raw_per_kg_dry"] * lp["msw_collection"] / 1000
        + r["plastic_ar_per_kg_dry"] * lp["mpw_collection_sorting"] / 1000
        + Eliq * lp["chemicals_catalysts"] / 1000
        + r["H2_import_kg"] * lp["h2_import_EF"]
        + r["feed"].dry["ash"] * lp["ash_landfill"] / 1000
        + (-e["net_power"] / 3.6 * lp["grid_EF"] if e["net_power"] < 0 else 0.0)
    )
    ccs = 1.0 if r["ccs"] else 0.0
    Ibio = 1e3 * (ecom - ccs * MCO2 * c["agr"]) / prod + lp["fuel_td"]
    eu_ = 1e3 * MCO2 * r["fuels_C_share_jet"] * c["fuels"] / Ejet
    exu = rig = 0.0
    if cf == "incineration":
        exu = eu_
        rig = 1e3 * r["kg_ar_per_kg_dry"] * r["feed"].lhv_ar() * lp["wte_net_elec_eff"] * lp["grid_EF"] / (3.6 * prod)
    Ircf = 1e3 * (ecom + (1 - ccs) * MCO2 * c["agr"] + MCO2 * c["flue"]) / prod + eu_ - exu + rig + lp["fuel_td"]
    sb = s_b(r)
    S = sb * (Ibio <= 0.35 * 94) + (1 - sb) * (Ircf <= 0.30 * 94)
    return Ibio, Ircf, S


for k, r in R.items():
    for cf in ("none", "incineration"):
        Ib, Ir, S = eu(r, cf)
        mod = policy.eu(r, lp, p, cf)
        chk(15, f"EU I_bio {cf} {k}", Ib, mod["I_bio"], 1e-9)
        chk(15, f"EU I_RCF {cf} {k}", Ir, mod["I_rcf"], 1e-9)
        chk(16, f"EU eligible share {cf} {k}", S, mod["eligible_share"], 1e-9)
        chk(16, f"EU biogenic energy share {cf} {k}", s_b(r), mod["bio_energy_share"], 1e-9)


for k in [kk for kk in CASES if kk[0] == "us_residual_2018"]:
    r = R[k]
    m = tea.mfsp(r, tp)
    area = m["area"]
    fci = (
        (1 + tp["bop_frac_of_installed"])
        * sum(v for a, v in area.items() if a != "balance_of_plant")
        * (1 + tp["ic_frac_of_tic"])
        * (1 + tp["contingency"])
    )
    chk(17, f"FCI {k}", fci, m["FCI_MUSD"], 1e-9)
    var, Ejy = tea.annual_flows(r, tp)
    O = sum(var.values()) + tp["labor"] + (tp["maintenance"] + tp["insurance_tax"]) * m["installed_MUSD"]
    loan = 0.6 * fci
    i_l = tp["loan_rate"]
    n = int(tp["loan_term"])
    L = int(tp["life_yr"])
    pay = loan * i_l / (1 - (1 + i_l) ** -n)
    ps = area["A600_power"] / m["installed_MUSD"]
    wc = tp["working_capital"] * fci
    spend = [0.08, 0.60, 0.32]
    drawn = np.cumsum([loan * f for f in spend])

    def npv(P):
        cf = {t: -fci * 0.4 * f - (drawn[j] - loan * f / 2) * i_l for j, (t, f) in enumerate(zip((-2, -1, 0), spend))}
        cf[0] -= wc
        bal = loan
        for t in range(1, L + 1):
            Rt = P * Ejy / 1e6
            It = bal * i_l if t <= n else 0.0
            Bt = pay - It if t <= n else 0.0
            bal -= Bt
            Dt = fci * (1 - ps) * (tea.MACRS7[t - 1] if t <= 8 else 0) + fci * ps * (
                tea.MACRS20[t - 1] if t <= 21 else 0
            )
            cf[t] = Rt - O - It - Bt - tp["tax_rate"] * (Rt - O - It - Dt) + (wc if t == L else 0.0)
        return sum(v / (1 + tp["irr"]) ** t for t, v in cf.items())

    chk(18, f"MFSP {k}", brentq(npv, -500, 2000, xtol=1e-12), m["MFSP_USD_GJ"], 1e-7)
require("numbers.json", "grid.csv", "envelope.csv")
N = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
for ccs in (False, True):
    for x in (0.0, 0.2, 0.4):
        d = N[f"cost|{ccs}|{x}"]
        if d["abatement_USD_t"] is not None:
            chk(
                19,
                f"abatement {ccs} {x}",
                1e3 * (d["MFSP"] - tp["fossil_jet_price"]) / (89 - d["CI_us_mix"]),
                d["abatement_USD_t"],
                1e-9,
            )

# eq. (19) with the case's own counterfactual, as reported at the limits (Figure 13c, Supplementary Table 17)
if (ROOT / "results" / "ext_tea_at_limits.csv").exists():
    for _, r in pd.read_csv(ROOT / "results" / "ext_tea_at_limits.csv").iterrows():
        for x, mf, ci, ab in (("x0", r.MFSP_x0, r.CI_x0, r.abatement_x0), ("x*", r.MFSP_xstar, r.CI_xstar, r.abatement_xstar)):
            chk(19, f"abatement {r.archetype} {r.method} {x} {r.fossil_jet_price}", 1e3 * (mf - r.fossil_jet_price) / (89 - ci), ab, 1e-9)

G, E = pd.read_csv(ROOT / "results" / "grid.csv"), pd.read_csv(ROOT / "results" / "envelope.csv")


def xstar(xs, ci, thr, xcl):
    if ci[0] > thr:
        return None
    for i in range(1, len(xs)):
        if ci[i] > thr:
            xg = xs[i - 1] + (thr - ci[i - 1]) * (xs[i] - xs[i - 1]) / (ci[i] - ci[i - 1])
            return min(xg, xcl)
    return min(xs[-1], xcl)


ncmp = 0
for (a, pl, ccs), g in G.groupby(["archetype", "plastic", "ccs"]):
    g = g.sort_values("x")
    xs, cl = g.x.values, g.Cl_dry.values
    xcl = float(np.interp(p["feed_Cl_max_dry"], cl, xs)) if cl.max() > p["feed_Cl_max_dry"] else xs[-1]
    if cl[0] > p["feed_Cl_max_dry"]:
        continue
    for cf in ("none", "landfill", "incineration", "us_mix"):
        for t in ev.TARGETS:
            col = f"CI_{cf}"
            if col not in g:
                continue
            mine = xstar(xs, g[col].values, ev.threshold(t, lp), xcl)
            if mine is None:
                continue
            e = E[(E.archetype == a) & (E.plastic == pl) & (E.ccs == ccs) & (E.method == col) & (E.target == t)]
            if len(e):
                e = e.iloc[0]
                chk(20, f"x* grid interpolation {a} {pl} {ccs} {cf} {t}", mine, float(e.x_star_grid), 1e-9)
                chk(20, f"x* exact within 0.2 pp of grid {a} {pl} {ccs} {cf} {t}", min(abs(float(e.x_star) - mine), 0.002), abs(float(e.x_star) - mine), 1e-12)
                if e.status in ("cross", "chlorine") and 0 < float(e.x_star) < xs[-1]:
                    r = plant.run_case(a, pl, float(e.x_star), bool(ccs), p)
                    if e.status == "cross":
                        chk(20, f"CI(x*) = threshold {a} {pl} {ccs} {cf} {t}", lca.carbon_intensity(r, lp, cf)["CI"], ev.threshold(t, lp), 5e-4)
                    else:
                        chk(20, f"Cl(x*) = cap {a} {pl} {ccs} {cf} {t}", r["feed"].dry["Cl"], p["feed_Cl_max_dry"], 1e-4)
                ncmp += 1

u = np.linspace(0.001, 0.999, 999)
for a_, c_, d_ in ((0.0, 0.3, 1.0), (-50, 0, 50), (0.6, 0.7, 0.85)):
    x = np.where(
        u < (c_ - a_) / (d_ - a_),
        a_ + np.sqrt(u * (d_ - a_) * (c_ - a_)),
        d_ - np.sqrt((1 - u) * (d_ - a_) * (d_ - c_)),
    )
    ref = triang.ppf(u, (c_ - a_) / (d_ - a_), loc=a_, scale=d_ - a_)
    chk(21, f"triangular inverse ({a_},{c_},{d_})", float(np.max(np.abs(x - ref))), 0.0, 1e-9)
    chk(21, "model sampler", float(np.max(np.abs(uq.tri_ppf(u, a_, c_, d_) - x))), 0.0, 1e-12)
A, B, AB = uq.saltelli(2**14, 3, seed=1)
sc = lambda U: -math.pi + 2 * math.pi * U
f = lambda X: np.sin(X[..., 0]) + 7 * np.sin(X[..., 1]) ** 2 + 0.1 * X[..., 2] ** 4 * np.sin(X[..., 0])
fA, fB, fAB = f(sc(A)), f(sc(B)), f(sc(AB))
V = np.var(np.concatenate([fA, fB]), ddof=1)
S1 = np.array([np.mean(fB * (fAB[i] - fA)) / V for i in range(3)])
ST = np.array([0.5 * np.mean((fA - fAB[i]) ** 2) / V for i in range(3)])
m1, mt, _ = uq.sobol_indices(fA, fB, fAB)
chk(22, "S1 as printed = model", float(np.max(np.abs(S1 - m1))), 0.0, 1e-12)
chk(22, "ST as printed = model", float(np.max(np.abs(ST - mt))), 0.0, 1e-12)
Vt = 0.5 + 49 / 8 + 0.1 * math.pi**4 / 5 + 0.01 * math.pi**8 / 18
S1a = np.array([(0.5 * (1 + 0.1 * math.pi**4 / 5) ** 2) / Vt, 49 / 8 / Vt, 0.0])
chk(22, "S1 Ishigami vs analytic", float(np.max(np.abs(S1 - S1a))), 0.0, 0.02)

for what, printed, val in [
    ("h_fg", 2.442, H2O_VAP_25C),
    ("x_H2", 0.95, p["ft_H2_conv_max"]),
    ("eta_MP", 0.20, p["eta_MP"]),
    ("eta_LP", 0.15, p["eta_LP_penalty"]),
    ("gas cooled to 200 C", 200, p["T_syngas_cooled"] - 273.15),
    ("m_s", 0.17, p["steam_to_dry_feed"]),
    ("r_SC", 0.4, p["min_steam_to_C"]),
    ("f_loss 2%", 0.02, p["heat_loss_frac"]),
    ("e_TD", 1.0, lp["fuel_td"]),
    ("eta_LFG", 0.255, lp["lf_capture_energy_eff"]),
    ("30% x 85%", 0.30 * 0.85, lp["lf_capture_energy_eff"]),
    ("u", 0.01, lp["wte_bottom_ash_C"]),
    ("eta_WtE", 0.16, lp["wte_net_elec_eff"]),
    ("F", 0.5, lp["lf_F"]),
    ("OX", 0.1, lp["lf_OX"]),
    ("MCF", 1.0, lp["lf_MCF"]),
    ("IPCC DOCf", 0.5, lp["lf_DOCf"]),
    ("GWP", 28, lp["gwp_ch4_bio"]),
    ("f_BOP", 0.119, tp["bop_frac_of_installed"]),
    ("f_ic", 0.421, tp["ic_frac_of_tic"]),
    ("f_cont", 0.20, tp["contingency"]),
    ("working capital 15%", 0.15, tp["working_capital"]),
    ("L", 30, tp["life_yr"]),
    ("loan share 60%", 0.60, 1 - tp["equity_frac"]),
    ("loan rate 8%", 0.08, tp["loan_rate"]),
    ("loan term 10", 10, tp["loan_term"]),
    ("tau", 0.21, tp["tax_rate"]),
    ("i", 0.10, tp["irr"]),
    ("scale exponent", 0.7, tp["scale_exp"]),
    ("construction 8/60/32", 1.0, float(tea.CONSTR == [0.08, 0.60, 0.32])),
    ("fossil comparator CORSIA", 89, lp["baseline_corsia"]),
    ("fossil comparator EU", 94, lp["baseline_eu"]),
    ("Cl cap 1 wt%", 0.01, p["feed_Cl_max_dry"]),
    ("jet C12", 12, 12),
    ("M_CO2 kg/mol", 0.044009, lca.MCO2 / 1000),
]:
    chk("text", what, printed, val, 1e-9)

print(f"{NCHK[0]} checks, {len(FAIL)} failures ({ncmp} blending limits recomputed from the grid)")
for f_ in FAIL[:40]:
    print("  ", f_)
sys.exit(1 if FAIL else 0)
