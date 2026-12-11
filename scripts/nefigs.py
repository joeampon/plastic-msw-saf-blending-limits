import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch, Rectangle
from matplotlib.path import Path as MPath
import figstyle as S
from figdata import (
    G,
    MCX,
    SOB,
    MC,
    MC_CASES,
    THR,
    CLMAX,
    US,
    US14,
    MIX,
    CF4,
    JET,
    JET_LO,
    JET_HI,
    SOB_N,
    CD_A,
    CD_B,
    sel,
    env,
    x_cl,
    mc_band,
    num,
    PNICE,
    RES,
    FIG,
    lp,
)
from wsaf import plant, tea, policy, feedstock as fs, uncertainty as uq, envelope as ev

GRID = "#e9e9e9"


def letter(ax, l, dx=-0.16, dy=1.10):
    ax.text(dx, dy, l, transform=ax.transAxes, fontsize=13, fontweight="bold", va="bottom", ha="left")


def ygrid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def xgrid(ax):
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def box_legend(ax_or_fig, handles, **kw):
    kw.setdefault("frameon", True)
    lg = ax_or_fig.legend(handles=handles, **kw)
    lg.get_frame().set_linewidth(0.6)
    return lg


def thr(ax, y, txt, x=None, ha="left", va="bottom", col="#6f6f6f", ls=(0, (4, 2.5)), lw=0.9):
    ax.axhline(y, color=col, lw=lw, ls=ls, zorder=1.5)
    if txt:
        x0, x1 = ax.get_xlim()
        xx = x if x is not None else (x0 + 0.02 * (x1 - x0) if ha == "left" else x1 - 0.02 * (x1 - x0))
        ax.text(
            xx,
            y,
            txt,
            fontsize=S.FS_XS,
            color=col,
            ha=ha,
            va=va,
            zorder=6,
            bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=0.85),
        )


def cl_shade(ax, xmax, ytxt, arch=US):
    xc = x_cl(arch)
    ax.axvspan(xc, xmax, color="#eef1f4", lw=0, zorder=0)
    ax.text(xc + 0.8, ytxt, "Cl > 1 wt%", fontsize=S.FS_XS, color="#6f6f6f", va="bottom", ha="left", style="italic")


def save(fig, name):
    S.save(fig, FIG / name)


def fig4():
    V = pd.read_csv(RES / "validation.csv")
    det = json.loads((RES / "validation_detail.json").read_text(encoding="utf-8"))
    GH = dict(
        pd.read_csv(ROOT / "data" / "validation" / "epa_ghgrp_wte_biogenic_fraction.csv")[["statistic", "value"]].values
    )
    fig = plt.figure(figsize=(S.W2, 128 * S.MM))
    axs = [
        fig.add_axes([0.085, 0.605, 0.36, 0.33]),
        fig.add_axes([0.6, 0.605, 0.37, 0.33]),
        fig.add_axes([0.085, 0.115, 0.36, 0.33]),
        fig.add_axes([0.6, 0.115, 0.37, 0.33]),
    ]
    ax = axs[0]
    sets = [
        ("V3", "Swanson design case", "o", "#2b7bba", 100),
        ("V4 Swindon pilot (fixed", "Swindon pilot", "s", "#e9a23b", 100),
        ("V5", "Commercial gasifier", "D", "#1ca37b", 1),
    ]
    lim = (0, 55)
    ax.fill_between(lim, [l - 5 for l in lim], [l + 5 for l in lim], color="#eef1f4", lw=0, zorder=0)
    ax.plot(lim, lim, color="#3d3d3d", lw=0.9, zorder=1)
    for key, lab, mk, c, sc in sets:
        v = V[V.test.str.startswith(key)]
        if key.startswith("V4"):
            v = v[v.quantity.str.startswith("H2O share")]
        ax.plot(v.reference * sc, v.model * sc, mk, ms=6, color=c, mec="white", mew=0.7, ls="", label=lab, zorder=4)
    ax.text(53, 2, "1:1 ± 5 points", fontsize=S.FS_XS, color="#6f6f6f", va="bottom", ha="right", style="italic")
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ax.set_xlabel("Reference (mol%)")
    ax.set_ylabel("This model (mol%)")
    ax.set_title("Gas composition", loc="left")
    lg = ax.legend(loc="upper left", fontsize=S.FS_XS - 0.3, handletextpad=0.2, borderpad=0.35, labelspacing=0.25)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    xgrid(ax)
    letter(ax, "a", -0.16, 1.06)
    ax = axs[1]
    v = V[V.test.str.startswith("V4")]
    rows = [
        ("H2/CO", "H$_2$/CO\n(mol mol$^{-1}$)"),
        ("CO2/CO", "CO$_2$/CO\n(mol mol$^{-1}$)"),
        ("O2 demand", "O$_2$/feed\n(kg kg$^{-1}$ ×10)"),
    ]
    w = 0.36
    for i, (q, _) in enumerate(rows):
        r = v[v.quantity.str.startswith(q)].iloc[0]
        f = 10 if q.startswith("O2") else 1
        ax.bar(
            i - w / 2, r.reference * f, w, color="#c9ced4", edgecolor="white", lw=0.6, label="Pilot" if i == 0 else None
        )
        ax.bar(
            i + w / 2,
            r.model * f,
            w,
            color="#2b7bba",
            edgecolor="white",
            lw=0.6,
            label="This model" if i == 0 else None,
        )
        d = (r.model / r.reference - 1) * 100
        ax.text(
            i,
            max(r.reference, r.model) * f + 0.12,
            f"{d:+.0f}%".replace("-", "−"),
            ha="center",
            va="bottom",
            fontsize=S.FS_XS,
            fontweight="bold",
            color="#262626",
        )
    ax.set_xticks(range(3), [r[1] for r in rows], fontsize=S.FS_S)
    ax.set_ylim(0, 4.2)
    ax.set_ylabel("Ratio")
    ax.set_title("Steam–O$_2$ RDF pilot (Swindon)", loc="left")
    lg = ax.legend(loc="upper center", ncol=2, fontsize=S.FS_XS - 0.3, borderpad=0.35)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "b", -0.16, 1.06)
    ax = axs[2]
    c = det["corsia_blends"]
    t = det["corsia_tagged"][US]
    nn = np.linspace(0, 1, 11)
    ax.fill_between(nn * 100, CD_A + CD_B * nn, t["intercept"] + t["slope"] * nn, color="#efe8f7", lw=0, zorder=0)
    ax.plot(nn * 100, CD_A + CD_B * nn, color=S.CORSIA_DEF, lw=1.8, ls=(0, (5, 2.5)), label="ICAO default")
    ax.plot(nn * 100, t["intercept"] + t["slope"] * nn, color="#2b7bba", lw=2.0, label="This plant")
    ax.plot(
        np.array(c["nbc"]) * 100,
        c["ci"],
        "o",
        ms=4.5,
        color="#e0742a",
        mec="white",
        mew=0.6,
        zorder=4,
        label="Plastic blends",
    )
    ax.set_xlabel("Non-biogenic share of feed carbon (%)")
    ax.set_ylabel("Core value (g CO$_2$e MJ$^{-1}$)")
    ax.set_title("CORSIA default value (core LCA)", loc="left")
    ax.set_ylim(0, 240)
    ax.set_xlim(0, 100)
    ax.text(
        3,
        228,
        f"{t['intercept']:.1f} + {t['slope']:.0f}·NBC",
        fontsize=S.FS_XS,
        color="#2b7bba",
        fontweight="bold",
        va="top",
    )
    ax.text(3, 208, f"{CD_A} + {CD_B}·NBC", fontsize=S.FS_XS, color=S.CORSIA_DEF, fontweight="bold", va="top")
    lg = ax.legend(loc="lower right", fontsize=S.FS_XS - 0.3, borderpad=0.35, labelspacing=0.3)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "c", -0.16, 1.06)
    ax = axs[3]
    vals = [
        ("EPA", float(V[V.quantity == "EPA material-flow composition"].model.iloc[0]), S.BASE[US], None),
        ("¹⁴C", float(V[V.quantity == "14C-anchored (calibrated)"].model.iloc[0]), S.BASE[US14], None),
        (
            "US",
            1 - float(GH["median_biogenic_fraction"]),
            "#5b6b7c",
            (
                float(GH["p75"]) - float(GH["median_biogenic_fraction"]),
                float(GH["median_biogenic_fraction"]) - float(GH["p25"]),
            ),
        ),
        ("Swiss", 0.48, "#9aa0a6", (0.04, 0.04)),
    ]
    for i, (_, v_, col, err) in enumerate(vals):
        ax.bar(i, v_ * 100, 0.66, color=col, edgecolor="white", lw=0.6)
        top = v_ * 100
        if err:
            ax.errorbar(
                [i], [v_ * 100], yerr=[[err[0] * 100], [err[1] * 100]], color="#1a1a1a", lw=1.0, capsize=3, capthick=1.0
            )
            top += err[1] * 100
        ax.text(i, top + 1.2, f"{v_ * 100:.0f}%", ha="center", va="bottom", fontsize=S.FS_XS, fontweight="bold")
    ax.set_xticks(range(4), [v[0] for v in vals], fontsize=S.FS_S)
    ax.set_ylim(0, 70)
    for x0, x1, t in ((-0.4, 1.4, "model"), (1.6, 3.4, "measured")):
        ax.plot([x0, x1], [-0.17, -0.17], color="#7f7f7f", lw=0.8, transform=ax.get_xaxis_transform(), clip_on=False)
        ax.text(
            (x0 + x1) / 2,
            -0.2,
            t,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="top",
            fontsize=S.FS_XS - 0.3,
            color="#4a4a4a",
        )
    ax.set_ylabel("Fossil share of carbon (%)")
    ax.set_title("US combusted MSW", loc="left")
    ygrid(ax)
    letter(ax, "d", -0.16, 1.06)
    save(fig, "Fig4_model_checks")


POLY_MK = {"PE": "o", "PS": "^", "PET": "D", "us_residual_2018": "s", "PVC": None}


def _xcl_pvc():
    d = sel(US, "PVC", False)
    return float(np.interp(CLMAX, d.Cl_dry, d.x)) * 100


def _poly(ax, col, sc, xmax=90, pvc=True):
    for pl in S.POLY:
        if pl == "PVC" and not pvc:
            continue
        d = sel(US, pl, False)
        d = d[d.x <= (xmax if pl != "PVC" else 5.0) / 100]
        x, y = d.x.values * 100, d[col].values * sc
        c = S.POLY_COL[pl]
        ok = d.Cl_dry.values <= CLMAX
        if pl == "PVC":
            ax.plot(x, y, color=c, lw=1.3, ls=(0, (1.5, 1.5)), zorder=2)
        elif ok.all():
            ax.plot(x, y, color=c, lw=2.0, zorder=3, marker=POLY_MK[pl], ms=3.8, markevery=6, mec="white", mew=0.5)
        else:
            xc = float(np.interp(CLMAX, d.Cl_dry, d.x)) * 100
            yc = float(np.interp(xc, x, y))
            i = int(np.argmin(ok))
            ax.plot(
                np.r_[x[:i], xc],
                np.r_[y[:i], yc],
                color=c,
                lw=2.0,
                zorder=3,
                marker=POLY_MK[pl],
                ms=3.8,
                markevery=6,
                mec="white",
                mew=0.5,
            )
            ax.plot(np.r_[xc, x[i:]], np.r_[yc, y[i:]], color=c, lw=1.1, ls=(0, (3, 2)), zorder=2)
            ax.plot(xc, yc, "o", ms=5, mfc="white", mec=c, mew=1.2, zorder=4)


def fig5():
    fig, axs = plt.subplots(2, 2, figsize=(S.W2, 128 * S.MM))
    fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.085, wspace=0.28, hspace=0.42)
    specs = [
        ("jet_MJ", 1.0, "GJ per dry tonne of feed", (3.5, 13), "Jet fuel yield"),
        ("carbon_eff", 100, "% of feed carbon", (24, 39), "Carbon recovered in liquid fuels"),
        ("H2_CO_raw", 1.0, "mol mol$^{-1}$", (0.7, 1.4), "H$_2$/CO at reformer exit"),
        ("CI_none", 1.0, "g CO$_2$e MJ$^{-1}$", (40, 275), "Jet carbon intensity, no capture"),
    ]
    for ax, (col, sc, lab, yl, title), l in zip(axs.flat, specs, "abcd"):
        ax.set_xlim(0, 90)
        ax.set_ylim(*yl)
        ax.set_xticks(range(0, 91, 15))
        if col == "CI_none":
            thr(ax, THR["CORSIA 10%"], "10% below 89", ha="left")
            thr(ax, THR["50%"], "50% below 89", ha="left")
            d = sel(US, MIX, False)
            ax.plot(
                d.x * 100, CD_A + CD_B * d.fossil_C_share, color=S.CORSIA_DEF, lw=1.5, ls=(0, (5, 2, 1, 2)), zorder=2
            )
            ax.text(
                52, 128, "ICAO default value\n(US resin mix)", fontsize=S.FS_XS, color=S.CORSIA_DEF, ha="left", va="top"
            )
        _poly(ax, col, sc, pvc=False)
        ax.set_xlabel("Added plastic (wt% of feed)")
        ax.set_ylabel(lab)
        ax.set_title(title, loc="left")
        ygrid(ax)
        letter(ax, l, -0.12, 1.04)
    h = [
        Line2D([], [], color=S.POLY_COL[p], lw=2.0, marker=POLY_MK[p], ms=3.8, mec="white", label=S.POLY_LAB[p])
        for p in S.POLY
        if p != "PVC"
    ]
    h += [
        Line2D(
            [], [], color="none", lw=0, label=f"PVC: over Cl cap at {_xcl_pvc():.1f}%, not drawn"
        ),
        Line2D(
            [],
            [],
            color="#3d3d3d",
            lw=1.1,
            ls=(0, (3, 2)),
            marker="o",
            ms=5,
            mfc="white",
            markevery=[0],
            label="beyond 1 wt% Cl cap",
        ),
    ]
    box_legend(fig, h, loc="upper center", bbox_to_anchor=(0.53, 1.01), ncol=3, fontsize=S.FS_XS)
    save(fig, "Fig5_blending_physics")


GROUPS = [
    ("Jet combustion (fossil C)", ["fuel_combustion_fossil"], "#262626"),
    ("AGR CO$_2$ vented (fossil)", ["agr_vent_fossil"], "#6b6b6b"),
    ("Flue CO$_2$ (fossil)", ["flue_fossil"], "#a7a7a7"),
    (
        "Collection, chemicals, storage, other",
        [
            "msw_collection",
            "plastic_collection_sorting",
            "chemicals",
            "h2_import",
            "ash",
            "ccs_transport_storage",
            "fuel_td",
        ],
        "#cdbb9e",
    ),
    ("Landfill counterfactual (net)", ["counterfactual_credit"], S.CF["landfill"]),
    ("Exported power", ["power"], "#69bfe9"),
    ("Stored biogenic CO$_2$", ["ccs_biogenic_removal"], S.CAP[True]),
]


def _ci_bars(ax, arch, show_y):
    rows = [(c, x) for c in (False, True) for x in (0.0, 0.2, 0.4)]
    labs = []
    for j, (ccs, x) in enumerate(rows):
        r = G[(G.archetype == arch) & (G.plastic == MIX) & (G.ccs == ccs) & np.isclose(G.x, x)].iloc[0]
        y = j + (0.45 if ccs else 0)
        pos = neg = 0.0
        for _, ks, col in GROUPS:
            v = sum(r[f"br_landfill_{k}"] for k in ks)
            if abs(v) < 1e-9:
                continue
            ax.barh(y, v, 0.72, left=pos if v >= 0 else neg, color=col, edgecolor="white", lw=0.5)
            if v >= 0:
                pos += v
            else:
                neg += v
        ax.plot(r.CI_landfill, y, "D", ms=6, color="white", mec="#c0392b", mew=1.6, zorder=6)
        ax.text(pos + 4, y, num(r.CI_landfill), fontsize=S.FS_XS, fontweight="bold", va="center", color="#c0392b")
        labs.append((y, f"{x * 100:.0f}% plastic" + ("*" if x * 100 > 30.2 else "")))
    ax.axvline(0, color="#262626", lw=0.8)
    ax.axvline(THR["50%"], color="#6f6f6f", lw=1.0, ls=(0, (4, 2.5)))
    ax.text(THR["50%"] + 2, -0.75, "50% below 89", fontsize=S.FS_XS, color="#6f6f6f", va="center")
    ax.set_yticks([l[0] for l in labs], [l[1] for l in labs] if show_y else [""] * 6)
    ax.set_ylim(5.95, -1.1)
    ax.set_xlim(-120, 235)
    for yc, t in ((1, "No capture"), (4.45, "CO$_2$ capture")):
        if show_y:
            ax.text(
                -0.4,
                yc,
                t,
                transform=ax.get_yaxis_transform(),
                rotation=90,
                ha="center",
                va="center",
                fontsize=S.FS_S,
                fontweight="bold",
                color=S.CAP[t != "No capture"],
            )
    ax.set_xlabel("Contribution to jet CI (g CO$_2$e MJ$^{-1}$)")
    ax.set_title(S.BASE_LAB[arch], loc="left", color=S.BASE[arch])
    xgrid(ax)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)


def _sankey(ax, r):
    src = [("Fossil carbon", "fossil", "#4a4a4a"), ("Biogenic carbon", "bio", "#1ca37b")]
    snk = [
        ("Liquid fuels", "fuels", "#e0742a"),
        ("AGR CO$_2$\n(stored)", "agr", "#13958f"),
        ("Flue CO$_2$\n(vented)", "flue", "#9aa0a6"),
    ]
    F = {(s, k): r[f"C_{k}_{s}"] / r.C_feed for _, s, _ in src for _, k, _ in snk}
    gap, W0, W1 = 0.035, 0.0, 1.0
    tot = 1 + gap * (len(src) - 1)
    y = 1.0
    lnode = {}
    for name, s, c in src:
        h = sum(F[(s, k)] for _, k, _ in snk) / tot
        lnode[s] = [y - h, y]
        y -= h + gap / tot
        ax.add_patch(Rectangle((W0 - 0.05, lnode[s][0]), 0.05, h, fc=c, ec="none"))
        ax.text(
            W0 - 0.07,
            lnode[s][0] + h / 2,
            f"{name}\n{h * tot * 100:.0f}%",
            ha="right",
            va="center",
            fontsize=S.FS_XS,
            fontweight="bold",
            color=c,
        )
    tot2 = 1 + gap * (len(snk) - 1)
    y = 1.0
    rnode = {}
    for name, k, c in snk:
        h = sum(F[(s, k)] for _, s, _ in src) / tot2
        rnode[k] = [y - h, y]
        y -= h + gap / tot2
        ax.add_patch(Rectangle((W1, rnode[k][0]), 0.05, h, fc=c, ec="none"))
        ax.text(
            W1 + 0.07,
            rnode[k][0] + h / 2,
            f"{name}\n{h * tot2 * 100:.0f}%",
            ha="left",
            va="center",
            fontsize=S.FS_XS,
            fontweight="bold",
            color=S.shade(c, 0.15),
        )
    lcur = {s: lnode[s][1] for _, s, _ in src}
    rcur = {k: rnode[k][1] for _, k, _ in snk}
    for _, s, sc in src:
        for _, k, _ in snk:
            f = F[(s, k)]
            hl, hr = f / tot, f / tot2
            y0a, y0b = lcur[s] - hl, lcur[s]
            y1a, y1b = rcur[k] - hr, rcur[k]
            lcur[s] -= hl
            rcur[k] -= hr
            xm = 0.5
            verts = [(W0, y0b), (xm, y0b), (xm, y1b), (W1, y1b), (W1, y1a), (xm, y1a), (xm, y0a), (W0, y0a), (W0, y0b)]
            codes = [
                MPath.MOVETO,
                MPath.CURVE4,
                MPath.CURVE4,
                MPath.CURVE4,
                MPath.LINETO,
                MPath.CURVE4,
                MPath.CURVE4,
                MPath.CURVE4,
                MPath.CLOSEPOLY,
            ]
            ax.add_patch(
                PathPatch(MPath(verts, codes), fc=S.tint(sc, 0.35 if s == "fossil" else 0.25), ec="none", alpha=0.75)
            )
    ax.set_xlim(-0.55, 1.62)
    ax.set_ylim(-0.03, 1.03)
    ax.axis("off")


def fig6():
    fig = plt.figure(figsize=(S.W2, 150 * S.MM))
    ax_a = fig.add_axes([0.17, 0.56, 0.36, 0.37])
    ax_b = fig.add_axes([0.62, 0.56, 0.36, 0.37])
    _ci_bars(ax_a, US, True)
    _ci_bars(ax_b, US14, False)
    letter(ax_a, "a", -0.46, 1.05)
    letter(ax_b, "b", -0.1, 1.05)
    ax_c = fig.add_axes([0.6, 0.03, 0.3, 0.33])
    r = G[(G.archetype == US) & (G.plastic == MIX) & (G.ccs) & np.isclose(G.x, 0.2)].iloc[0]
    _sankey(ax_c, r)
    ax_c.set_title(
        "Fate of feed carbon, 20% plastic, with capture",
        loc="center",
        fontsize=S.FS + 0.4,
        fontweight="bold",
        x=0.53,
        pad=10,
    )
    letter(ax_c, "c", -0.62, 1.07)
    h = [Patch(color=c, label=g) for g, _, c in GROUPS] + [
        Line2D([], [], marker="D", ls="", ms=6, color="white", mec="#c0392b", mew=1.6, label="Net carbon intensity")
    ]
    box_legend(
        fig,
        h,
        loc="upper left",
        bbox_to_anchor=(0.06, 0.4),
        ncol=1,
        fontsize=S.FS_XS,
        title="Contributions in a and b",
        title_fontsize=S.FS_XS,
        alignment="left",
    )
    save(fig, "Fig6_ci_breakdown")


def _heat(ax, arch, show_y):
    targets = list(ev.TARGETS)
    rows = [(ccs, cf) for ccs in (False, True) for cf in CF4]
    Mx = np.zeros((len(rows), len(targets)))
    ST = np.empty_like(Mx, dtype=object)
    for i, (ccs, cf) in enumerate(rows):
        for j, t in enumerate(targets):
            e = env(arch, f"CI_{cf}", t, ccs)
            Mx[i, j], ST[i, j] = e.x_star * 100, e.status
    im = ax.imshow(Mx, cmap=S.SEQ, vmin=0, vmax=50, aspect="auto")
    for i in range(Mx.shape[0]):
        for j in range(Mx.shape[1]):
            v, st = Mx[i, j], ST[i, j]
            c = "white" if v > 26 else ("#8a8a8a" if st == "none" else S.INK)
            ax.text(
                j,
                i,
                "–" if st == "none" else ("<1" if 0 < v < 1 else f"{v:.0f}"),
                ha="center",
                va="center",
                fontsize=S.FS,
                fontweight="bold",
                color=c,
            )
            if st == "chlorine":
                ax.text(j + 0.44, i - 0.33, "Cl", ha="right", va="top", fontsize=S.FS_XS - 0.3, color=c)
    for k in range(1, Mx.shape[1]):
        ax.axvline(k - 0.5, color="white", lw=1.6)
    for k in range(1, Mx.shape[0]):
        ax.axhline(k - 0.5, color="white", lw=1.6 if k != 4 else 5)
    ax.set_xticks(
        range(len(targets)), [S.TARGET_LAB[t].replace(" %", "%") for t in targets], fontsize=S.FS_XS, linespacing=1.05
    )
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), [S.CF_LAB[cf] for _, cf in rows] if show_y else [""] * len(rows), fontsize=S.FS_XS)
    if show_y:
        for k, (_, cf) in enumerate(rows):
            ax.get_yticklabels()[k].set_color(S.shade(S.CF[cf], 0.25))
            ax.get_yticklabels()[k].set_fontweight("bold")
    ax.tick_params(length=0, pad=3)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(S.BASE_LAB[arch], color=S.BASE[arch], pad=30)
    return im


def fig7():
    fig = plt.figure(figsize=(S.W2, 160 * S.MM))
    ax_a = fig.add_axes([0.235, 0.6, 0.3, 0.3])
    ax_b = fig.add_axes([0.58, 0.6, 0.3, 0.3])
    cax = fig.add_axes([0.915, 0.62, 0.014, 0.26])
    im = _heat(ax_a, US, True)
    _heat(ax_b, US14, False)
    for y0, t, c in ((1.5, "No capture", S.CAP[False]), (5.5, "CO$_2$ capture", S.CAP[True])):
        ax_a.text(
            -0.7,
            y0,
            t,
            transform=ax_a.get_yaxis_transform(),
            rotation=90,
            ha="center",
            va="center",
            fontsize=S.FS_S,
            fontweight="bold",
            color=S.shade(c, 0.2),
        )
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.set_label("Blending limit (wt% plastic)")
    cb.ax.tick_params(labelsize=S.FS_XS)
    letter(ax_a, "a", -0.62, 1.2)
    letter(ax_b, "b", -0.08, 1.2)
    ax = fig.add_axes([0.095, 0.075, 0.37, 0.4])
    xmax = 60
    ax.set_xlim(0, xmax)
    ax.set_ylim(-100, 130)
    cl_shade(ax, xmax, 116)
    thr(ax, THR["CORSIA 10%"], "10% below 89", ha="left")
    thr(ax, THR["50%"], "50% below 89", ha="right", x=xmax - 1)
    thr(ax, THR["EU 70%"], "70% below 94", ha="right", x=xmax - 1, va="top")
    ax.axhline(0, color="#262626", lw=0.7)
    d = sel(US, MIX, True)
    m = d.x <= xmax / 100
    xb, lo, _, hi = mc_band(US, True, "CI_us_mix")
    ax.fill_between(xb, lo, hi, color=S.CF["us_mix"], alpha=0.16, lw=0, zorder=1)
    for cf in CF4:
        ax.plot(d.x[m] * 100, d[f"CI_{cf}"][m], color=S.CF[cf], lw=2.2, zorder=3, label=S.CF_LAB[cf])
        e = env(US, f"CI_{cf}", "50%", True)
        if e.status == "cross":
            ax.plot(e.x_star * 100, THR["50%"], "o", ms=7, color=S.CF[cf], mec="white", mew=1.0, zorder=5)
            ax.annotate(
                f"{e.x_star * 100:.0f}%",
                (e.x_star * 100, THR["50%"]),
                xytext={"none": (-10, 8), "landfill": (22, -42)}.get(cf, (0, 9)),
                textcoords="offset points",
                va="bottom",
                arrowprops=dict(arrowstyle="-", color=S.CF[cf], lw=0.7) if cf == "landfill" else None,
                ha="center",
                fontsize=S.FS_XS,
                fontweight="bold",
                color=S.shade(S.CF[cf], 0.2),
            )
    ax.set_xlabel("Added plastic (wt%, US resin mix)")
    ax.set_ylabel("Jet carbon intensity (g CO$_2$e MJ$^{-1}$)")
    ax.set_title("With CO$_2$ capture, EPA baseline", loc="left")
    h = [Line2D([], [], color=S.CF[cf], lw=2.2, label=S.CF_LAB[cf]) for cf in CF4]
    h += [Patch(color=S.CF["us_mix"], alpha=0.16, label="US fate mix, 5–95% (MC)")]
    box_legend(ax, h, loc="lower right", fontsize=S.FS_XS - 0.3, ncol=1)
    ygrid(ax)
    letter(ax, "c", -0.17, 1.04)
    ax = fig.add_axes([0.6, 0.075, 0.385, 0.4])
    rows = ["none", "landfill", "us_mix", "incineration"]
    for i, cf in enumerate(rows):
        ax.axvspan(i - 0.45, i + 0.45, color=S.tint(S.CF[cf], 0.9), lw=0, zorder=0)
        for arch, dx, mk in ((US, -0.15, "o"), (US14, 0.15, "D")):
            q = MCX[
                (MCX.archetype == arch)
                & (MCX.plastic == MIX)
                & (MCX.ccs)
                & (MCX.method == f"CI_{cf}")
                & (MCX.target == "50%")
            ].iloc[0]
            e = env(arch, f"CI_{cf}", "50%", True)
            c = S.BASE[arch]
            v = e.x_star * 100
            ax.errorbar(
                [i + dx],
                [v],
                yerr=[[v - q.p5 * 100], [q.p95 * 100 - v]],
                fmt="none",
                ecolor=c,
                elinewidth=1.3,
                capsize=3.5,
                capthick=1.3,
                zorder=3,
            )
            ax.plot(
                [i + dx, i + dx], [q.p25 * 100, q.p75 * 100], color=c, lw=5, alpha=0.35, solid_capstyle="butt", zorder=3
            )
            ax.plot(i + dx, v, mk, ms=7.5 if mk == "o" else 6.5, color=c, mec="white", mew=1.0, zorder=4)
            ax.text(
                i + dx,
                q.p95 * 100 + 1.5,
                f"{v:.0f}" + ("\nCl" if e.status == "chlorine" else ""),
                ha="center",
                va="bottom",
                fontsize=S.FS_XS,
                fontweight="bold",
                color=c,
                linespacing=0.95,
            )
    thr(ax, 0, None)
    ax.set_xticks(
        range(len(rows)),
        [
            {"none": "None", "landfill": "Landfill", "us_mix": "US fate\nmix", "incineration": "Incineration"}[r]
            for r in rows
        ],
        fontsize=S.FS_XS,
    )
    for k, r in enumerate(rows):
        ax.get_xticklabels()[k].set_color(S.shade(S.CF[r], 0.25))
        ax.get_xticklabels()[k].set_fontweight("bold")
    ax.set_xlim(-0.55, 3.55)
    ax.set_ylim(0, 58)
    ax.set_ylabel("Blending limit (wt% plastic)")
    ax.set_title("50% below 89, with capture", loc="left")
    h = [
        Line2D([], [], marker="o", ls="", ms=7, color=S.BASE[US], mec="white", label="EPA baseline"),
        Line2D([], [], marker="D", ls="", ms=6.5, color=S.BASE[US14], mec="white", label="¹⁴C-anchored"),
        Line2D([], [], color="#6f6f6f", lw=1.3, marker="_", ms=6, label="5–95% (MC)"),
        Line2D([], [], color="#6f6f6f", lw=5, alpha=0.35, label="25–75%"),
    ]
    box_legend(ax, h, loc="upper left", fontsize=S.FS_XS - 0.3, ncol=2)
    ygrid(ax)
    letter(ax, "d", -0.13, 1.04)
    save(fig, "Fig7_blending_envelope")


RB = [
    ("phys", S.CF["landfill"], "-", "Physical, otherwise landfilled"),
    ("cdef", S.CORSIA_DEF, "-", "CORSIA default − landfill credit"),
    ("cact1", S.CAP[True], "-", "CORSIA actual − credit, capture"),
    ("cact1nb", S.CAP[True], (0, (4, 2)), "same, biogenic storage credited"),
    ("cact0", "#5b6b7c", (0, (1, 1.2)), "CORSIA actual − credit, no capture"),
]


def _radar(ax):
    arch = S.ARCHS
    ang = np.linspace(0, 2 * np.pi, len(arch), endpoint=False)
    methods = [
        ("CI_landfill", True, S.CF["landfill"], "Physical (10% below 89)", "-"),
        ("corsia_actual_biocredit_landfill", True, S.CAP[True], "CORSIA actual, biogenic credited", (0, (3, 1.6))),
        ("corsia_actual_landfill", True, "#0b5e5a", "CORSIA actual (central reading)", "-"),
        ("corsia_default_landfill", False, S.CORSIA_DEF, "CORSIA default", "-"),
    ]
    for m, ccs, c, lab, ls in methods:
        v = []
        clb = []
        for a in arch:
            e = env(a, m, "CORSIA 10%", ccs)
            v.append(0 if e.status == "none" else e.x_star * 100)
            clb.append(e.status == "chlorine")
        vv = np.r_[v, v[0]]
        aa = np.r_[ang, ang[0]]
        ax.plot(aa, vv, color=c, lw=1.8, ls=ls, label=lab, marker="o", ms=3.5, mec="white", mew=0.4)
        for a_, v_, cb in zip(ang, v, clb):
            if cb:
                ax.plot(a_, v_, "o", ms=6.5, mfc="white", mec=c, mew=1.4, zorder=6)
        ax.fill(aa, vv, color=c, alpha=0.08)
    ax.set_xticks(
        ang,
        [S.ARCH_TICK[a] if a not in (US, US14) else ("US EPA" if a == US else "US ¹⁴C") for a in arch],
        fontsize=S.FS_XS,
        fontweight="bold",
    )
    ax.tick_params(axis="x", pad=7)
    ax.set_ylim(0, 50)
    ax.set_yticks([10, 20, 30, 40, 50], [""] * 5)
    # radial labels drawn on top of the polygons, in the sector between the two US spokes
    for rv, lab in zip((10, 20, 30, 40, 50), ("10", "20", "30", "40", "50%")):
        ax.text(np.deg2rad(30), rv, lab, fontsize=S.FS_XS - 0.3, color="#6f6f6f", ha="center", va="center", zorder=20,
                bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.9))
    ax.grid(color="#d9d9d9", lw=0.6)
    ax.spines["polar"].set_color("#bfbfbf")
    return ax


def fig9():
    fig = plt.figure(figsize=(S.W2, 100 * S.MM))
    col = {k: c for k, c, _l, _t in RB}
    top, h = 0.13, 0.65
    axes = [
        fig.add_axes([0.085, top, 0.25, h]),
        fig.add_axes([0.405, top, 0.25, h]),
        fig.add_axes([0.78, top, 0.205, h]),
    ]
    for k, arch in enumerate((US, US14)):
        ax = axes[k]
        d = sel(arch, MIX, True)
        d0 = sel(arch, MIX, False)
        ax.set_xlim(0, 60)
        ax.set_ylim(-25, 185)
        thr(ax, THR["CORSIA 10%"], None)
        thr(ax, THR["50%"], None)
        for yv, t in ((THR["CORSIA 10%"], f"{THR['CORSIA 10%']:.1f}"), (THR["50%"], f"{THR['50%']:.1f}")):
            ax.text(61, yv, t, fontsize=S.FS_XS, color="#6f6f6f", va="center", ha="left", clip_on=False)
        ax.axhline(0, color="#262626", lw=0.7)
        ax.plot(d0.x * 100, d0.corsia_actual_landfill, color=col["cact0"], lw=2.0, ls=(0, (1, 1.2)))
        ax.plot(d.x * 100, d.corsia_default_landfill, color=col["cdef"], lw=2.0)
        ax.plot(d.x * 100, d.corsia_actual_landfill, color=col["cact1"], lw=2.0)
        ax.plot(d.x * 100, d.corsia_actual_biocredit_landfill, color=col["cact1"], lw=1.6, ls=(0, (4, 2)))
        ax.plot(d.x * 100, d.CI_landfill, color=col["phys"], lw=2.0)
        for mth, ccs, c in (
            ("corsia_actual_landfill", True, col["cact1"]),
            ("corsia_actual_biocredit_landfill", True, col["cact1"]),
            ("CI_landfill", True, col["phys"]),
            ("corsia_default_landfill", True, col["cdef"]),
        ):
            e = env(arch, mth, "CORSIA 10%", ccs)
            if e.status == "cross":
                ax.plot(e.x_star * 100, THR["CORSIA 10%"], "o", ms=6, color=c, mec="white", mew=1.0, zorder=5)
        cl_shade(ax, 60, 168, arch)
        ax.set_title(S.BASE_LAB[arch], loc="left", color=S.BASE[arch])
        ax.set_xlabel("Added plastic (wt%)")
        if k == 0:
            ax.set_ylabel("Jet carbon intensity (g CO$_2$e MJ$^{-1}$)")
        else:
            ax.tick_params(axis="y", labelleft=False)
        ygrid(ax)
        letter(ax, "ab"[k], -0.25 if k == 0 else -0.08, 1.05)
    box_legend(
        fig,
        [Line2D([], [], color=c, lw=2.0, ls=ls_, label=l) for _, c, ls_, l in RB],
        loc="upper center",
        bbox_to_anchor=(0.5, 1.0),
        ncol=3,
        fontsize=S.FS_XS,
    )
    ax = axes[2]
    for arch in (US, US14):
        d = sel(arch, MIX, True)
        ax.fill_between(d.x * 100, 0, d.eu_eligible_incineration * 100, color=S.BASE[arch], alpha=0.12, lw=0)
        ax.plot(
            d.x * 100,
            d.eu_eligible_incineration * 100,
            color=S.BASE[arch],
            lw=2.2,
            label=S.BASE_SHORT[arch] + ",\ncentral reading",
        )
    _p0 = plant.load_process_params()
    for arch in (US, US14):
        xb = np.round(np.arange(0, 0.601, 0.025), 3)
        yb = [
            policy.eu(plant.run_case(arch, MIX, float(x), True, _p0), lp, _p0, "incineration", ex_use="broad")[
                "eligible_share"
            ]
            * 100
            for x in xb
        ]
        ax.plot(
            xb * 100,
            yb,
            color=S.BASE[arch],
            lw=1.4 if arch == US else 1.1,
            ls=(0, (4, 2)) if arch == US else (2, (4, 2)),
        )
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 105)
    cl_shade(ax, 60, 48, US)
    ax.set_xlabel("Added plastic (wt%)")
    ax.set_ylabel("Fuel creditable under EU rules (%)")
    ax.set_title("EU, with capture", loc="left")
    from matplotlib.legend_handler import HandlerTuple

    hh, ll = ax.get_legend_handles_labels()
    hh.append(
        (
            Line2D([], [], color=S.BASE[US], lw=1.4, ls=(0, (4, 2))),
            Line2D([], [], color=S.BASE[US14], lw=1.4, ls=(3, (4, 2))),
        )
    )
    ll.append("both, broad reading")
    lg = ax.legend(
        hh,
        ll,
        handler_map={tuple: HandlerTuple(ndivide=None, pad=0)},
        loc="upper right",
        bbox_to_anchor=(1.0, 0.92),
        fontsize=S.FS_XS - 0.5,
        handlelength=1.8,
        borderpad=0.3,
        labelspacing=0.25,
    )
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "c", -0.36, 1.05)
    save(fig, "Fig9_rule_books")


def fig10():
    fig = plt.figure(figsize=(S.W2, 175 * S.MM))
    ax = fig.add_axes([0.125, 0.6, 0.86, 0.33])
    archs = S.ARCHS
    ww = 0.2
    ser = [
        ("Default value", lambda r0, r1: CD_A + CD_B * r0.fossil_C_share, S.tint(S.CORSIA_DEF, 0.45)),
        ("Default − landfill credit", lambda r0, r1: r1.corsia_default_landfill, S.CORSIA_DEF),
        ("Actual − credit, capture", lambda r0, r1: r1.corsia_actual_landfill, S.CAP[True]),
        (
            "same, biogenic storage credited",
            lambda r0, r1: r1.corsia_actual_biocredit_landfill,
            S.tint(S.CAP[True], 0.5),
        ),
    ]
    for j, a in enumerate(archs):
        r0 = sel(a, MIX, False).iloc[0]
        r1 = sel(a, MIX, True).iloc[0]
        for k, (lab, f, c) in enumerate(ser):
            v = f(r0, r1)
            x = j + (k - 1.5) * ww
            ax.bar(x, v, ww * 0.9, color=c, edgecolor="white", lw=0.4, label=lab if j == 0 else None)
            ax.text(
                x,
                max(v, 0) + 2,
                "0" if abs(v) < 0.05 else f"{v:.1f}",
                ha="center",
                va="bottom",
                rotation=90,
                fontsize=S.FS_XS - 0.3,
                zorder=4,
                bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none"),
            )
    ax.axhline(
        THR["CORSIA 10%"],
        color="#c0392b",
        lw=1.2,
        ls=(0, (4, 2)),
        zorder=0.8,
        label=f"CORSIA threshold, {THR['CORSIA 10%']:.1f}",
    )
    ax.set_xticks(range(len(archs)), [S.ARCH_LAB[a].replace(" income", "\nincome").replace(" (", "\n(") for a in archs])
    ax.set_xlim(-0.5, len(archs) - 0.5)
    ax.set_ylim(0, 150)
    ax.set_ylabel("CORSIA value, no added plastic\n(g CO$_2$e MJ$^{-1}$)")
    ax.set_title("CORSIA values of jet from MSW alone", loc="left")
    lg = ax.legend(loc="upper right", ncol=2, fontsize=S.FS_XS - 0.3)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    ax.tick_params(axis="x", length=0)
    letter(ax, "a", -0.115, 1.04)
    ax.set_ylim(0, 155)
    ax = fig.add_axes([0.1, 0.05, 0.4, 0.4], projection="polar")
    _radar(ax)
    ax.set_title(
        f"Blending limit at {THR['CORSIA 10%']:.1f} g CO$_2$e MJ$^{{-1}}$",
        fontsize=S.FS + 0.4,
        fontweight="bold",
        pad=24,
        x=0.5,
    )
    ax.plot([], [], "o", ms=6.5, mfc="white", mec="#3d3d3d", mew=1.4, ls="", label="open marker: 1 wt% Cl cap binds")
    lg = ax.legend(
        loc="center left",
        bbox_to_anchor=(1.32, 0.5),
        ncol=1,
        fontsize=S.FS_XS,
        handlelength=2.2,
        title="Accounting rule (landfill counterfactual)",
        title_fontsize=S.FS_XS,
        alignment="left",
    )
    lg.get_frame().set_linewidth(0.6)
    ax.text(-0.2, 1.17, "b", transform=ax.transAxes, fontsize=13, fontweight="bold")
    save(fig, "Fig10_corsia_by_composition")


def fig11():
    grp = [
        ("Food", ["food"], "#1ca37b"),
        ("Paper, card", ["paper_cardboard"], "#69bfe9"),
        ("Yard, wood", ["yard_green", "wood"], "#7aa84a"),
        ("Textiles, rubber, leather", ["textiles", "rubber_leather", "textiles_14C", "rubber_leather_14C"], "#d888b5"),
        ("Nappies, hygiene", ["nappies"], "#f2c879"),
        ("Plastic", ["plastic"], "#e0742a"),
        ("Glass, metal, inert, other", ["glass", "metal", "misc_inorganic", "other"], "#b8bec6"),
    ]
    fig = plt.figure(figsize=(S.W2, 92 * S.MM))
    ax = fig.add_axes([0.2, 0.12, 0.42, 0.61])
    for i, a in enumerate(S.ARCHS):
        c = fs.archetype(a)
        tot = sum(c.values())
        left = 0
        for _, ks, col in grp:
            v = sum(c.get(k, 0) for k in ks) / tot * 100
            ax.barh(i, v, 0.72, left=left, color=col, edgecolor="white", lw=0.7)
            if v > 6:
                ax.text(
                    left + v / 2,
                    i,
                    f"{v:.0f}",
                    ha="center",
                    va="center",
                    fontsize=S.FS_XS,
                    fontweight="bold",
                    color="white" if col in ("#1ca37b", "#e0742a", "#7aa84a") else S.INK,
                )
            left += v
    ax.set_yticks(range(len(S.ARCHS)), [S.ARCH_LAB[a] for a in S.ARCHS])
    ax.set_ylim(len(S.ARCHS) - 0.5, -0.5)
    for k in range(len(S.ARCHS)):
        ax.get_yticklabels()[k].set_fontweight("bold")
    ax.set_xlim(0, 100)
    ax.set_xlabel("As-received composition (wt%)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    box_legend(
        fig,
        [Patch(color=c, label=g) for g, _, c in grp],
        ncol=4,
        fontsize=S.FS_XS,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.0),
        columnspacing=0.9,
        handlelength=1.0,
    )
    fig.text(0.01, 0.83, "a", fontsize=13, fontweight="bold", va="top")
    specs = [
        ("fossil_C_share", 100, "Fossil share\nof carbon (%)", (0, 65), "#4a4a4a"),
        ("moisture_ar", 100, "Moisture\n(wt%)", (0, 50), "#69bfe9"),
        ("feed_LHV_dry", 1, "Dry LHV\n(MJ kg$^{-1}$)", (0, 26), "#e9a23b"),
    ]
    for k, (cl, sc, lab, xl, c) in enumerate(specs):
        bx = fig.add_axes([0.675 + k * 0.108, 0.12, 0.085, 0.61])
        vals = [sel(a, MIX, False).iloc[0][cl] * sc for a in S.ARCHS]
        bx.barh(range(len(vals)), vals, 0.66, color=c, edgecolor="white")
        for i, v in enumerate(vals):
            bx.text(v + xl[1] * 0.03, i, f"{v:.0f}", fontsize=S.FS_XS, fontweight="bold", va="center")
        bx.set_xlim(*xl)
        bx.set_ylim(len(vals) - 0.5, -0.5)
        bx.set_yticks([])
        bx.spines["left"].set_visible(False)
        bx.set_title(lab, fontsize=S.FS_S, linespacing=1.35)
        xgrid(bx)
        bx.locator_params(axis="x", nbins=3)
    fig.text(0.632, 0.83, "b", fontsize=13, fontweight="bold", va="top")
    save(fig, "Fig11_msw_compositions")


def _xheat(ax, method, target, ccs, show_y=True, vmax=50):
    Mx = np.zeros((len(S.POLY), len(S.ARCHS)))
    ST = np.empty_like(Mx, dtype=object)
    for i, pl in enumerate(S.POLY):
        for j, a in enumerate(S.ARCHS):
            e = env(a, method, target, ccs, plastic=pl)
            Mx[i, j], ST[i, j] = e.x_star * 100, e.status
    im = ax.imshow(Mx, cmap=S.SEQ, vmin=0, vmax=vmax, aspect="auto")
    for i in range(Mx.shape[0]):
        for j in range(Mx.shape[1]):
            v, st = Mx[i, j], ST[i, j]
            t = "–" if st == "none" else ("<1" if v < 1 else f"{v:.0f}")
            c = "white" if v > 26 else S.INK
            ax.text(j, i, t, ha="center", va="center", fontsize=S.FS, fontweight="bold", color=c)
            if st == "chlorine":
                ax.text(j + 0.44, i - 0.33, "Cl", ha="right", va="top", fontsize=S.FS_XS - 0.3, color=c)
    for k in range(1, Mx.shape[1]):
        ax.axvline(k - 0.5, color="white", lw=1.5 if k != 2 else 5)
    for k in range(1, Mx.shape[0]):
        ax.axhline(k - 0.5, color="white", lw=1.5)
    ax.set_xticks(range(len(S.ARCHS)), [S.ARCH_TICK[a] for a in S.ARCHS], fontsize=S.FS_XS, linespacing=1.0)
    ax.set_yticks(range(len(S.POLY)), [S.POLY_LAB[p] for p in S.POLY] if show_y else [""] * len(S.POLY))
    if show_y:
        for k, p in enumerate(S.POLY):
            ax.get_yticklabels()[k].set_color(S.shade(S.POLY_COL[p], 0.2))
            ax.get_yticklabels()[k].set_fontweight("bold")
    ax.tick_params(length=0, pad=3)
    for sp in ax.spines.values():
        sp.set_visible(False)
    nr = len(S.POLY)
    for lo, hi, lab in ((-0.45, 1.45, "US residual"), (1.55, 5.45, "Income group")):
        ax.plot([lo, hi], [nr + 0.5, nr + 0.5], color="#7f7f7f", lw=0.8, clip_on=False)
        ax.text((lo + hi) / 2, nr + 0.62, lab, ha="center", va="top", fontsize=S.FS_XS, clip_on=False)
    ax.set_xlim(-0.5, 5.5)
    ax.set_ylim(nr - 0.5, -0.5)
    return im


def fig12():
    fig = plt.figure(figsize=(S.W2, 160 * S.MM))
    ax_a = fig.add_axes([0.135, 0.615, 0.345, 0.3])
    ax_b = fig.add_axes([0.545, 0.615, 0.345, 0.3])
    cax = fig.add_axes([0.915, 0.63, 0.014, 0.27])
    im = _xheat(ax_a, "CI_landfill", "50%", True)
    _xheat(ax_b, "corsia_actual_landfill", "CORSIA 10%", True, show_y=False)
    ax_a.set_title("Physical, landfill: 50% below 89", loc="left", fontsize=S.FS)
    ax_b.set_title(f"CORSIA actual value ≤ {THR['CORSIA 10%']:.1f} (central reading)", loc="left", fontsize=S.FS)
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.set_label("Blending limit (wt% plastic)")
    cb.ax.tick_params(labelsize=S.FS_XS)
    letter(ax_a, "a", -0.37, 1.08)
    letter(ax_b, "b", -0.06, 1.08)
    ax = fig.add_axes([0.29, 0.07, 0.68, 0.385])
    cases = [
        ("us_residual_2018|CI_landfill|50%", "Physical, landfill (EPA)", S.CF["landfill"]),
        ("us_residual_2018|CI_us_mix|50%", "Physical, US fate mix (EPA)", S.CF["us_mix"]),
        ("us_residual_2018_14C|CI_us_mix|50%", "Physical, US fate mix (¹⁴C)", S.BASE[US14]),
        ("us_residual_2018_14C|corsia_actual_lec|CORSIA 10%", "CORSIA threshold (¹⁴C)", S.CAP[True]),
    ]
    cases = [c for c in cases if c[0] in set(SOB.case)]
    top = SOB.groupby("param").ST.max().sort_values(ascending=False).head(9).index.tolist()
    y = np.arange(len(top))
    hgt = 0.2
    for k, (cs, lab, c) in enumerate(cases):
        g = SOB[SOB.case == cs].set_index("param").loc[top]
        yy = y + (k - (len(cases) - 1) / 2) * hgt
        ax.barh(yy, g.ST.clip(lower=0), hgt * 0.92, color=c, edgecolor="white", lw=0.4, label=lab)
        ax.errorbar(
            g.ST.clip(lower=0),
            yy,
            xerr=[(g.ST - g.ST_lo).clip(lower=0), (g.ST_hi - g.ST).clip(lower=0)],
            fmt="none",
            ecolor="#262626",
            elinewidth=0.7,
            capsize=1.6,
            capthick=0.7,
        )
    ax.set_yticks(y, [PNICE.get(t, t) for t in top])
    ax.set_ylim(len(top) - 0.5, -0.6)
    for k in range(len(top)):
        ax.get_yticklabels()[k].set_fontweight("bold")
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(0.75, float(np.ceil((SOB[SOB.param.isin(top)].ST_hi.max() + 0.02) * 10) / 10)))
    ax.set_xlabel("Total-order Sobol index of the blending limit (share of variance)")
    ax.set_title(f"What carries the uncertainty (top {len(top)} of {len(uq.ranged())} inputs)", loc="left")
    lg = ax.legend(
        loc="lower right",
        fontsize=S.FS_XS,
        title=f"Case (N = {SOB_N:,}; bars: 95% bootstrap interval)",
        title_fontsize=S.FS_XS,
        alignment="left",
    )
    lg.get_frame().set_linewidth(0.6)
    xgrid(ax)
    letter(ax, "c", -0.41, 1.04)
    save(fig, "Fig12_what_moves_the_limit")


def mfsp_parts(x, ccs, tp):
    p = plant.load_process_params()
    r = plant.run_case(US, MIX, x, ccs, p)
    tp = dict(tp, glass_disposal_fee=-tp["tipping_fee"])
    full = tea.mfsp(r, tp)["MFSP_USD_GJ"]
    groups = {
        "Tipping fee (credit)": ["tipping_fee"],
        "MRF operation, plastic": ["mrf_opex", "plastic_price"],
        "Metal credit": ["metal_credit"],
        "Fixed O&M": ["labor", "maintenance", "insurance_tax"],
        "Chemicals, catalyst, disposal": [
            "ash_disposal",
            "glass_disposal_fee",
            "naoh_price",
            "ft_catalyst",
            "other_varopex",
            "hydroprocessing_opex",
        ],
        "CO$_2$ transport, storage": ["ccs_ts_cost"],
        "Co-product credits": ["elec_price_export", "elec_price_import", "diesel_price", "naphtha_price"],
    }
    out = {}
    for g, keys in groups.items():
        t2 = dict(tp)
        [t2.__setitem__(k, 0.0) for k in keys]
        out[g] = full - tea.mfsp(r, t2)["MFSP_USD_GJ"]
    out = {"Capital": full - sum(out.values()), **out}
    return out, full


PARTCOL = {
    "Capital": "#3f5e7d",
    "Fixed O&M": "#8fa8c0",
    "MRF operation, plastic": "#cdbb9e",
    "Metal credit": "#7a7a7a",
    "Chemicals, catalyst, disposal": "#1ca37b",
    "CO$_2$ transport, storage": "#6b4c9a",
    "Tipping fee (credit)": "#b5651d",
    "Co-product credits": "#d888b5",
}


def _mc_at(arch, ccs, key, xv):
    i_case = MC_CASES.index(f"{arch}|{MIX}|{ccs}")
    arr = MC[key][:, i_case, :]
    return np.array([np.interp(xv, MC["x"], row) for row in arr])


SHORT = {"none": "None", "landfill": "Landfill", "us_mix": "US fate mix"}
LIM_CASES = (("none", "No counterfactual"), ("landfill", "Otherwise landfilled"), ("us_mix", "US fate mix"))


def fig13():
    tp = tea.load_tea_params()
    E_ = pd.read_csv(RES / "envelope.csv")
    SW = pd.read_csv(RES / "rev_tea_sweep.csv")
    HV = pd.read_csv(RES / "hv_check.csv")
    jet_draw = MC["params"][:, list(MC["names"]).index("tea:fossil_jet_price")]
    fig = plt.figure(figsize=(S.W2, 112 * S.MM))
    ax = fig.add_axes([0.085, 0.30, 0.33, 0.58])
    labels, w = [], 0.36
    xpos = 0
    for k, arch in enumerate((US, US14)):
        d = sel(arch, MIX, True)
        m0 = float(d.MFSP_USD_GJ.iloc[0])
        b0 = _mc_at(arch, True, "MFSP", 0.0)
        xp = xpos + (k - 0.5) * w
        ax.bar(xp, m0, w * 0.92, color=S.BASE[arch], edgecolor="white", lw=0.5, label=S.BASE_SHORT[arch])
        lo_, hi_ = np.percentile(b0, [5, 95])
        ax.errorbar([xp], [m0], yerr=[[m0 - lo_], [hi_ - m0]], fmt="none", ecolor="#262626", elinewidth=0.9, capsize=2.5)
        ax.text(xp, 9.0, f"{m0:.1f}", ha="center", va="bottom", fontsize=S.FS_XS - 1.2, color="white", rotation=90, fontweight="bold")
        hv = HV[(HV.variant == "inert") & (HV.archetype == arch)].MFSP_x0_capture.iloc[0]
        ax.plot(xp, hv, marker="v", ms=5, color="white", mec="#262626", mew=1.0, zorder=6, ls="",
                label="Waste HHV 11.6 MJ kg$^{-1}$" if k == 0 else None)
    labels.append("0%")
    for j, (cf, lab) in enumerate(LIM_CASES):
        xpos = j + 1
        for k, arch in enumerate((US, US14)):
            e = E_[(E_.archetype == arch) & (E_.plastic == MIX) & (E_.ccs) & (E_.method == f"CI_{cf}") & (E_.target == "50%")].iloc[0]
            xs_ = float(e.x_star)
            d = sel(arch, MIX, True)
            mv = float(np.interp(xs_, d.x, d.MFSP_USD_GJ))
            b = _mc_at(arch, True, "MFSP", xs_)
            xp = xpos + (k - 0.5) * w
            ax.bar(xp, mv, w * 0.92, color=S.BASE[arch], edgecolor="white", lw=0.5,
                   hatch="////" if e.status == "chlorine" else None)
            lo_, hi_ = np.percentile(b, [5, 95])
            ax.errorbar([xp], [mv], yerr=[[mv - lo_], [hi_ - mv]], fmt="none", ecolor="#262626", elinewidth=0.9, capsize=2.5)
            bb = dict(boxstyle="square,pad=0.12", fc=S.BASE[arch], ec="none") if e.status == "chlorine" else None
            ax.text(xp, 9.0, f"{mv:.1f}", ha="center", va="bottom", fontsize=S.FS_XS - 1.2, color="white", rotation=90, fontweight="bold", bbox=bb)
            ax.text(xp, 1.2, f"{100 * xs_:.0f}%", ha="center", va="bottom", fontsize=S.FS_XS - 1.2, color="white", rotation=90, bbox=bb)
        labels.append(SHORT[cf])
    ax.axhspan(JET_LO, JET_HI, color="#c0392b", alpha=0.18, lw=0, zorder=0)
    ax.set_xticks(range(4), labels, fontsize=S.FS_XS - 0.4)
    ax.set_xlabel("No plastic | at the limit for 50% below 89", fontsize=S.FS_XS - 0.4)
    ax.set_ylabel("Jet selling price (USD$_{2023}$ GJ$^{-1}$)")
    ax.set_ylim(0, 56)
    ax.set_title("Selling price, with capture", loc="left")
    h = ax.get_legend_handles_labels()[0] + [Patch(facecolor="white", edgecolor="#262626", hatch="////", label="Chlorine cap sets the limit"), Patch(color="#c0392b", alpha=0.25, label="Fossil jet, 2023–24")]
    lg = fig.legend(handles=h, loc="lower left", bbox_to_anchor=(0.01, 0.0), fontsize=S.FS_XS - 0.2, ncol=3, handlelength=1.2, columnspacing=0.8)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "a", -0.17, 1.04)

    ax = fig.add_axes([0.535, 0.44, 0.19, 0.44])
    sw = SW[(SW.archetype == US) & SW.plastic_price.notna()]
    pp = np.sort(sw.plastic_price.unique())
    tf = np.sort(sw.tipping_fee.unique())
    Z = sw.pivot_table(index="tipping_fee", columns="plastic_price", values="dMFSP_20").loc[tf, pp].values
    vmax = float(np.nanmax(np.abs(Z)))
    im = ax.pcolormesh(pp, -tf, Z, cmap="RdBu_r", vmin=-vmax, vmax=vmax, shading="gouraud")
    cs = ax.contour(pp, -tf, Z, levels=[0], colors="#262626", linewidths=1.2)
    ax.clabel(cs, fmt={0: "no change"}, fontsize=S.FS_XS - 1.0)
    for v, lab in ((-tp["tipping_fee"], "US average"), (93.1, "Northeast"), (47.6, "Southeast")):
        ax.axhline(v, color="#4d4d4d", lw=0.6, ls=(0, (2, 2)))
        ax.text(
            pp[0] + 3,
            v + 0.8,
            lab,
            ha="left",
            va="bottom",
            fontsize=S.FS_XS - 1.0,
            color="#262626",
            bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.75),
        )
    ax.set_ylim(44.5, 97)
    ax.plot(tp["plastic_price"], -tp["tipping_fee"], "o", ms=5, color="white", mec="#262626", mew=1.2, zorder=5)
    ax.set_xlabel("Plastic price (USD t$^{-1}$)")
    ax.set_ylabel("Tipping fee (USD t$^{-1}$)")
    ax.set_title("20% plastic vs none", loc="left")
    cax = fig.add_axes([0.535, 0.235, 0.19, 0.022])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("Change in selling price (USD GJ$^{-1}$)", fontsize=S.FS_XS - 0.2)
    cb.ax.tick_params(labelsize=S.FS_XS - 0.8)
    letter(ax, "b", -0.42, 1.08)

    ax = fig.add_axes([0.845, 0.30, 0.145, 0.58])
    for j, (cf, lab) in enumerate(LIM_CASES):
        for k, arch in enumerate((US, US14)):
            e = E_[(E_.archetype == arch) & (E_.plastic == MIX) & (E_.ccs) & (E_.method == f"CI_{cf}") & (E_.target == "50%")].iloc[0]
            for ii, xv in enumerate((0.0, float(e.x_star))):
                d = sel(arch, MIX, True)
                ci = float(np.interp(xv, d.x, d[f"CI_{cf}"]))
                mv = float(np.interp(xv, d.x, d.MFSP_USD_GJ))
                v = (mv - JET) / (lp["baseline_corsia"] - ci) * 1000
                cid = _mc_at(arch, True, f"CI_{cf}", xv)
                mfd = _mc_at(arch, True, "MFSP", xv)
                red = lp["baseline_corsia"] - cid
                ac = np.where(red > 15, (mfd - jet_draw) / np.where(red > 15, red, 1) * 1000, np.nan)
                lo_, hi_ = np.nanpercentile(ac, [5, 95])
                xp = j + (k - 0.5) * 0.34 + (ii - 0.5) * 0.15
                ax.errorbar([xp], [v], yerr=[[max(v - lo_, 0)], [max(hi_ - v, 0)]], fmt="o" if ii else "s", ms=4.5,
                            color=S.BASE[arch], mfc=S.BASE[arch] if ii else "white", mec=S.BASE[arch], mew=1.0,
                            elinewidth=1.0, capsize=2)
    ax.set_xticks(range(3), [SHORT[c] for c, _ in LIM_CASES], fontsize=S.FS_XS - 0.4, rotation=35, ha="right", rotation_mode="anchor")
    ax.set_ylabel("USD t$^{-1}$ CO$_2$e avoided")
    ax.set_ylim(0, None)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
    ax.set_title("Abatement cost", loc="left")
    hh = [Line2D([], [], marker="s", ls="", ms=4.5, mfc="white", mec="#262626", label="No plastic"),
          Line2D([], [], marker="o", ls="", ms=4.5, color="#262626", label="At the limit")]
    lg = ax.legend(handles=hh, loc="upper left", fontsize=S.FS_XS - 0.6, handlelength=1.0)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "c", -0.55, 1.04)
    save(fig, "Fig13_price_of_the_limit")


def fig1():
    fig = plt.figure(figsize=(S.W2, 100 * S.MM))
    ax = fig.add_axes([0.1, 0.27, 0.38, 0.59])
    xmax = 60
    ax.set_xlim(0, xmax)
    ax.set_ylim(-50, 160)
    t50 = THR["50%"]
    ax.axhspan(-50, t50, color="#eeeeee", lw=0, zorder=0)
    thr(ax, t50, f"50% below 89 = {t50:.1f}", ha="right", x=xmax - 1)
    thr(ax, 89, "fossil jet, 89", ha="right", x=xmax - 1, col="#262626", ls="-", lw=0.8)
    cl_shade(ax, xmax, 150)
    for ccs in (False, True):
        d = sel(US, MIX, ccs)
        col = S.CAP[ccs]
        m = d.x <= xmax / 100
        if ccs:
            xb, lo, _, hi = mc_band(US, True, "CI_us_mix")
            ax.fill_between(xb, lo, hi, color=col, alpha=0.18, lw=0, zorder=1)
        ax.plot(
            d.x[m] * 100, d.CI_us_mix[m], color=col, lw=2.4, zorder=3, label="CO$_2$ capture" if ccs else "No capture"
        )
    e_ = env(US, "CI_us_mix", "50%", True)
    xs = e_.x_star * 100
    dd = sel(US, MIX, True)
    ys = float(np.interp(xs, dd.x * 100, dd.CI_us_mix))
    ax.plot([xs, xs], [-50, ys], color="#c0392b", lw=1.2, ls=(0, (2, 1.5)), zorder=4)
    ax.plot(xs, ys, "o", ms=8, color="#c0392b", mec="white", mew=1.2, zorder=5)
    lab = f"Blending limit\n{xs:.0f} wt% plastic" + ("\n(Cl cap binds)" if e_.status == "chlorine" else "")
    ax.annotate(
        lab,
        (xs, ys),
        xytext=(xs - 11, 126),
        fontsize=S.FS_S,
        fontweight="bold",
        color="#c0392b",
        ha="center",
        arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=1.0),
    )
    if e_.status == "chlorine" and pd.notna(e_.get("x_star_carbon_only", np.nan)):
        xc_ = float(e_.x_star_carbon_only) * 100
        if xc_ <= xmax:
            ax.plot(xc_, t50, "o", ms=6.5, mfc="white", mec="#c0392b", mew=1.2, zorder=8)
            ax.annotate(
                f"target alone:\n{xc_:.0f} wt%",
                (xc_, t50),
                xytext=(xc_ + 9, 12),
                fontsize=S.FS_XS,
                color="#c0392b",
                ha="center",
                arrowprops=dict(arrowstyle="-", color="#c0392b", lw=0.7),
            )
    ax.set_xlabel("Added plastic (wt%, US resin mix)")
    ax.set_ylabel("Jet CI, US fate mix (g CO$_2$e MJ$^{-1}$)")
    ax.set_title("How the blending limit is defined", loc="left")
    h = ax.get_legend_handles_labels()[0] + [
        Patch(color=S.CAP[True], alpha=0.18, label=f"5–95% of {MC['params'].shape[0]:,} draws"),
        Patch(color="#eeeeee", label="Below the 50% target"),
    ]
    # legend below panel a, so it covers neither the dotted line at the limit nor either marker
    lg = fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.29, 0.13), ncol=2, fontsize=S.FS_XS - 0.3,
                    handlelength=1.4, columnspacing=1.2, borderpad=0.35, labelspacing=0.3)
    lg.get_frame().set_linewidth(0.6)
    ygrid(ax)
    letter(ax, "a", -0.22, 1.04)
    ax = fig.add_axes([0.665, 0.27, 0.265, 0.47])
    cats = [
        ("fuels", "Liquid fuels", "#e0742a"),
        ("agr", "AGR CO$_2$ (capturable)", "#13958f"),
        ("flue", "Flue CO$_2$", "#8a8f96"),
    ]
    rows = [0.0, 0.2, 0.4]
    for j, xv in enumerate(rows):
        r = G[(G.archetype == US) & (G.plastic == MIX) & (~G.ccs) & np.isclose(G.x, xv)].iloc[0]
        left = 0.0
        for key, _, col in cats:
            for tg, f in (("fossil", 0.0), ("bio", 0.55)):
                v = r[f"C_{key}_{tg}"] / r.C_feed * 100
                ax.barh(j, v, 0.66, left=left, color=S.tint(col, f), edgecolor="white", lw=0.7)
                if v > 4.5:
                    ax.text(
                        left + v / 2,
                        j,
                        f"{v:.0f}",
                        ha="center",
                        va="center",
                        fontsize=S.FS_XS,
                        fontweight="bold",
                        color="white" if f == 0 else S.INK,
                    )
                left += v
        ax.text(102, j, f"{r.fossil_C_share * 100:.0f}%", ha="left", va="center", fontsize=S.FS_XS, fontweight="bold")
    ax.text(
        102, -0.62, "fossil\nshare", ha="left", va="center", fontsize=S.FS_XS - 0.3, color="#6f6f6f", linespacing=1.0
    )
    ax.set_yticks(range(3), ["MSW alone", "+20 wt%\nplastic", "+40 wt%\nplastic*"])
    ax.set_ylim(2.5, -0.9)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of feed carbon (%)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    hl = [Patch(color=col, label=f"{lab}, fossil") for key, lab, col in cats] + [
        Patch(color=S.tint(col, 0.55), label="biogenic") for key, lab, col in cats
    ]
    lg = fig.legend(
        handles=hl,
        ncol=2,
        loc="upper center",
        bbox_to_anchor=(0.78, 0.99),
        fontsize=S.FS_XS - 0.3,
        columnspacing=0.8,
        handlelength=1.0,
        labelspacing=0.3,
    )
    lg.get_frame().set_linewidth(0.6)
    fig.text(0.535, 0.97, "b", fontsize=13, fontweight="bold", va="top")
    save(fig, "Fig1_blending_limit_definition")


FIGS = {
    "fig4": fig4,
    "fig5": fig5,
    "fig6": fig6,
    "fig7": fig7,
    "fig9": fig9,
    "fig10": fig10,
    "fig11": fig11,
    "fig12": fig12,
    "fig13": fig13,
}
