from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Circle
import figstyle as S

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

SEC = {
    "prep": ("#e7f0f1", "#2e6e77", "#24585f"),
    "gas": ("#fbefe4", "#b96a2c", "#8f4f1d"),
    "syn": ("#e9f3e7", "#3d7f47", "#2f6637"),
    "util": ("#eeeeec", "#6b6a66", "#4a4a48"),
    "ccs": ("#e3f2f3", S.CAP[True], S.shade(S.CAP[True], 0.25)),
}
L = {
    "mat": "#262626",
    "syngas": "#c8742e",
    "fuel": "#3a8a45",
    "co2": S.CAP[True],
    "vent": "#8f8d87",
    "steam": "#c0392b",
    "power": "#3a62b0",
    "solid": "#8a6a46",
    "o2": "#55606b",
    "water": "#4f8fc0",
}


def _ax(fig, rect, w, h):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def line(ax, pts, col, lw=0.9, ls="-", head=True, z=3, hw=1.25, hl=1.6):
    pts = np.asarray(pts, float)
    if head and len(pts) >= 2:
        ax.plot(pts[:-1, 0].tolist() + [pts[-1, 0]], pts[:-1, 1].tolist() + [pts[-1, 1]], alpha=0)
        body = pts.copy()
        d = body[-1] - body[-2]
        n = np.hypot(*d)
        u = d / n if n else d
        body[-1] = body[-1] - u * hl * 0.9
        ax.plot(
            body[:, 0],
            body[:, 1],
            color=col,
            lw=lw,
            ls=ls,
            zorder=z,
            solid_joinstyle="miter",
            solid_capstyle="butt",
            dash_capstyle="butt",
        )
        tip = pts[-1]
        base = tip - u * hl
        perp = np.array([-u[1], u[0]])
        ax.add_patch(
            Polygon([tip, base + perp * hw / 2, base - perp * hw / 2], closed=True, fc=col, ec="none", zorder=z + 0.1)
        )
    else:
        ax.plot(pts[:, 0], pts[:, 1], color=col, lw=lw, ls=ls, zorder=z, solid_joinstyle="miter", solid_capstyle="butt")


FN_ = 8.2
FS_SEC = 8.6


def _legend_rows(ax, rows, y0, dy, x0=3.0, fs=FN_):
    for r, items in enumerate(rows):
        xx, yy = x0, y0 - r * dy
        for name, col, ls in items:
            ax.plot([xx, xx + 6.0], [yy, yy], color=col, lw=1.6, ls=ls)
            ax.text(xx + 7.2, yy, name, fontsize=fs, color="#3d3d3d", va="center")
            xx += 7.2 + 1.5 * len(name.replace("$_2$", "2")) + 4.5


def _fit_width(fig, width_mm=171.0, scale_all=False):
    """Set the drawing to the RSC double-column width (17.1 cm). By default text keeps its point size; with
    scale_all, text and line widths shrink with the drawing (used where the smallest text stays at or above 7 pt)."""
    from matplotlib.text import Text
    from matplotlib.lines import Line2D as _L
    from matplotlib.patches import Patch as _P

    w, h = fig.get_size_inches()
    k = width_mm * S.MM / w
    fig.set_size_inches(w * k, h * k)
    if scale_all:
        for t in fig.findobj(Text):
            t.set_fontsize(t.get_fontsize() * k)
        for o in fig.findobj(lambda o: isinstance(o, (_L, _P))):
            o.set_linewidth(o.get_linewidth() * k)


def fig1_process_flow(out):
    import csv
    from pfd_kit import PFD, GREY, INK as INK_

    js = json.loads((RES / "process_streams.json").read_text(encoding="utf-8"))
    c = js["cases"][1]
    if abs(c["x"] - 0.2) > 1e-9 or js["basis"]["capture"] is not True:
        raise RuntimeError("results/process_streams.json does not hold the 20 wt% case with capture")
    D = js["basis"]["plant_dry_t_per_h"]
    f1 = lambda k: f"{c[k]:,.1f}"
    f2 = lambda k: f"{c[k]:,.2f}"
    used = []

    def v(sid, key, fmt=f1):
        used.append((sid, key, c[key]))
        return fmt(key)

    e = PFD(183, 159, ybot=-24.0)
    y1 = 128
    cv = e.conveyor(13, y1 - 3.2, 15, 6.4)
    e.tag(20.5, y1 + 5.2, "M-101", "Materials\nrecovery")
    e.stream([(0, y1), cv["l"]], "solid")
    e.text(0.5, y1 + 1.4, f"S1  MSW\n{v('S1', 'raw_msw')}", va="bottom")
    e.stream([(20.5, y1 - 3.2), (20.5, y1 - 12)], "solid")
    e.text(22.1, y1 - 9.0, f"S2  metals,\nglass {v('S2', 'recovered_metal_glass')}")
    cr = e.crusher(40, y1 - 3.6, 12, 7.2)
    e.tag(46, y1 - 5.2, "M-102", "Blend, shred", va="top")
    e.stream([cv["r"], cr["l"]], "solid")
    e.text(34, y1 + 1.4, f"S3  {v('S3', 'residual_msw')}", ha="center", va="bottom")
    e.stream([(46, y1 + 18), (46, y1 + 3.6)], "solid")
    e.text(47.6, y1 + 12.5, f"S4  plastic\n{v('S4', 'plastic')}")
    dr = e.drum(66, y1 - 4.5, 22, 9)
    e.tag(77, y1 - 6.2, "D-101", "Rotary dryer", va="top")
    e.stream([cr["r"], dr["l"]], "solid")
    e.text(59, y1 + 1.4, f"S5  {v('S5', 'blend_ar')}", ha="center", va="bottom")
    e.stream([(80, y1 + 4.5), (80, y1 + 14)], "proc")
    e.text(77.4, y1 + 11.0, f"S6  water\nvapour {v('S6', 'dryer_water')}", ha="right")
    e.vessel(100, 112, 12, 32, "fluid")
    e.tag(113.6, 122, "R-101", "O$_2$/steam\ngasifier", ha="left", va="center")
    e.stream([dr["r"], (100, y1)], "solid")
    e.text(94, y1 + 1.4, f"S7  {v('S7', 'dried_feed')}", ha="center", va="bottom")
    e.flag(88.6, 140, "O$_2$", "r", "proc", w=8.4)
    e.stream([(97.0, 140), (100, 140)], "proc")
    e.text(98.6, 142.4, f"S8  oxidant\n{v('S8', 'oxidant')}", ha="right", va="bottom")
    e.flag(88.6, 116, "Steam", "r", "proc", w=10.2)
    e.stream([(98.8, 116), (100, 116)], "proc")
    e.text(93.7, 113.4, f"S9  {v('S9', 'steam')}", ha="center", va="top")
    e.stream([(106, 112), (106, 108), (113.8, 108)], "solid")
    e.flag(114, 108, "Char, ash", "r", "solid", w=14.0)
    e.text(121.0, 105.4, f"S18  {v('S18', 'char_ash', f1)}", ha="center", va="top")
    e.vessel(132, 116, 10, 26, "cat")
    e.tag(137, 113.6, "R-102", "Autothermal\nreformer", va="top")
    e.stream([(112, 137), (132, 137)], "proc")
    e.text(122, 138.6, "gasifier gas", ha="center", va="bottom")
    e.column(158, 114, 8, 26, trays=7)
    e.tag(162, 141.8, "T-101", "Quench,\nscrubber")
    e.stream([(142, 129), (158, 129)], "proc")
    # E-101: raw-gas cooler; the model recovers this heat as steam for B-301/G-301
    from matplotlib.patches import Circle as _Circ

    e.ax.add_patch(_Circ((150, 129), 2.5, fc="white", ec=INK_, lw=0.85, zorder=4))
    e.ax.plot([147.5, 148.6, 149.5, 150.5, 151.4, 152.5], [129, 130.6, 127.4, 130.6, 127.4, 129], color=INK_, lw=0.8, zorder=5)
    e.text(150, 131.9, "E-101", ha="center", va="bottom", bold=True)
    e.text(150, 125.8, "Syngas\ncooler", ha="center", va="top")
    e.text(150, 119.6, f"S10  {v('S10', 'raw_syngas')}", ha="center", va="top")
    e.stream([(162, 114), (162, 110.4)], "liq", arrow=False)
    e.flag(162, 104.8, "WW", "d", "liq", w=8.0)
    c["ww_total"] = c["condensate"] + c["HCl_NH3"]
    e.text(162, 103.4, f"S11  {v('S11', 'ww_total')}", ha="center", va="top")
    used.append(("S11", "condensate", c["condensate"]))
    used.append(("S11", "HCl_NH3", c["HCl_NH3"]))
    y2 = 82
    e.stream([(166, 134), (172, 134), (172, y2), (164.2, y2)], "proc")
    e.compressor(152, y2 - 4.5, 12, 9, flip=True)
    e.tag(158, y2 + 6.2, "C-101", "Compressor, 25 bar")
    e.vessel(128, y2 - 12, 10, 24, "cat")
    e.tag(133, y2 - 13.6, "R-103", "Sour water–\ngas shift", va="top")
    e.stream([(152, y2), (138.2, y2)], "proc")
    e.flag(149.8, y2 - 8, "Steam", "l", "proc", w=10.2)
    e.stream([(149.8, y2 - 8), (138.2, y2 - 8)], "proc")
    e.text(154.9, y2 - 11.4, f"S19  {v('S19', 'shift_steam')}", ha="center", va="center")
    e.column(104, y2 - 12, 8, 24, trays=7)
    e.tag(108, y2 - 13.6, "T-102", "Acid-gas\nremoval", va="top")
    e.stream([(128, y2), (112.2, y2)], "proc")
    # S20: shift knock-out water, separated from the shifted gas before acid-gas removal
    e.stream([(120, y2), (120, y2 - 3.6)], "liq", arrow=False)
    e.flag(120, y2 - 9.2, "WW", "d", "liq", w=8.0)
    e.text(120, y2 - 10.6, f"S20  {v('S20', 'shift_condensate')}", ha="center", va="top")
    e.compressor(84, y2 + 3.5, 12, 9, flip=True)
    e.tag(90, y2 + 1.8, "C-102", "CO$_2$ to 110 bar", va="top")
    e.stream([(104, y2 + 8), (96.2, y2 + 8)], "proc")
    e.text(90, y2 + 14.4, f"S12  CO$_2$ {v('S12', 'co2_agr')}", ha="center", va="bottom")
    e.stream([(84, y2 + 8), (73.2, y2 + 8)], "proc")
    e.flag(56.6, y2 + 8, "To storage", "l", "proc", w=16.6)
    e.text(56.6, y2 + 11.2, "no capture: vented", va="bottom", color=GREY, italic=True)
    e.stream([(104, y2 - 8), (6, y2 - 8), (6, 32), (12, 32)], "proc")
    e.text(
        55,
        y2 - 6.4,
        f"S13  clean syngas {v('S13', 'clean_syngas')}, H$_2$/CO {c['H2_CO_clean']:.2f}",
        ha="center",
        va="bottom",
    )
    used.append(("S13", "H2_CO_clean", c["H2_CO_clean"]))
    e.column(14, y2 - 2, 8, 22, trays=6)
    e.tag(23.6, y2 + 9, "A-101", "Air separation,\n95% O₂", ha="left", va="center")
    e.flag(2.5, y2 + 2, "Air", "r", "proc", w=8.0)
    e.stream([(10.5, y2 + 2), (14, y2 + 2)], "proc")
    e.stream([(14, y2 + 14), (8.5, y2 + 14)], "proc")
    e.text(7.6, y2 + 14, "N$_2$", ha="right")
    e.stream([(18, y2 + 20), (18, y2 + 23)], "proc")
    e.flag(18, y2 + 28.4, "O$_2$", "u", "proc", w=8.0)
    e.text(22.6, y2 + 25.6, "to R-101", va="center", color=GREY)
    y3 = 32
    e.vessel(12, y3 - 14, 12, 28, "tubes")
    e.tag(18, y3 - 15.6, "R-201", "Cobalt FT", va="top")
    e.stream([(18, y3 + 14), (18, y3 + 18), (23.8, y3 + 18)], "fuel")
    e.flag(24, y3 + 18, "FG", "r", "fuel", w=8.0)
    e.vessel(40, y3 - 12, 10, 24, "cat")
    e.tag(45, y3 - 13.6, "R-202", "Hydrocracker", va="top")
    e.stream([(24, y3), (40, y3)], "proc")
    e.text(32, y3 + 1.4, "wax,\nliquids", ha="center", va="bottom")
    e.stream([(24, y3 - 10), (31, y3 - 10), (31, y3 - 13.6)], "liq", arrow=False)
    e.flag(31, y3 - 19.2, "WW", "d", "liq", w=8.0)
    e.text(31, y3 - 8.6, f"S21  {v('S21', 'ft_water')}", ha="center", va="bottom")
    e.column(64, y3 - 16, 8, 32, trays=9)
    e.tag(68, y3 + 17.4, "T-201", "Fractionation")
    e.stream([(50, y3), (64, y3)], "proc")
    e.stream([(72, y3 + 12), (77.8, y3 + 12)], "fuel")
    e.flag(78, y3 + 12, "FG", "r", "fuel", w=8.0)
    e.tank(96, y3 - 5, 14, 10)
    e.tag(111.6, y3, "", "Jet fuel", ha="left", va="center")
    e.stream([(72, y3), (96, y3)], "prod")
    e.text(84, y3 + 1.6, f"S14  jet\n{v('S14', 'jet')}", ha="center", va="bottom")
    e.tank(96, y3 - 25, 14, 9)
    e.tag(111.6, y3 - 20.5, "", "Naphtha", ha="left", va="center")
    e.stream([(72, y3 - 12), (90, y3 - 12), (90, y3 - 20.5), (96, y3 - 20.5)], "liq")
    e.text(73.6, y3 - 10.4, f"S15  naphtha {v('S15', 'naphtha')}", va="bottom")
    e.text(111.6, y3 - 4.4, f"{c['jet_MW']:.0f} MW (LHV)", va="center", color=GREY)
    used.append(("S14", "jet_MW", c["jet_MW"]))
    e.boiler(132, y3 - 18, 16, 30)
    e.tag(130.4, y3 + 11.0, "B-301", "Boiler", ha="right", va="bottom")
    e.flag(120.6, y3 + 4, "FG", "r", "fuel", w=8.0)
    e.text(130.4, y3 + 6.4, f"S22  {v('S22', 'fuel_gas')}", ha="right", va="bottom")
    e.stream([(128.6, y3 + 4), (132, y3 + 4)], "fuel")
    e.flag(114.0, y3 - 10, "Char, ash", "r", "solid", w=14.0)
    e.stream([(128.0, y3 - 10), (132, y3 - 10)], "solid")
    e.stream([(140, y3 + 12), (140, y3 + 18), (145.8, y3 + 18)], "proc")
    e.flag(146, y3 + 18, "Flue gas", "r", "proc", w=13.0)
    e.text(152.5, y3 + 20.6, f"S16  CO$_2$ {v('S16', 'flue_co2')}", ha="center", va="bottom")
    tb = e.turbine(156, y3 - 4.5, 10, 9)
    e.tag(163, y3 - 6.4, "G-301", "Steam turbine", va="top")
    e.stream([(148, y3), (156, y3)], "proc")
    e.stream([tb["gen"], (181.5, y3)], "power")
    e.text(181.5, y3 + 1.6, f"{c['net_power_MW']:.0f} MW\nexport", ha="right", va="bottom", bold=True)
    used.append(("power", "net_power_MW", c["net_power_MW"]))
    e.stream([(148, y3 - 16.5), (152.8, y3 - 16.5)], "proc")
    e.flag(153, y3 - 16.5, "Steam", "r", "proc", w=10.2)
    e.text(164.4, y3 - 16.5, "to R-101/103", va="center", color=GREY)
    e.stream([(140, y3 - 18), (140, y3 - 21.5)], "solid", arrow=False)
    e.flag(140, y3 - 27.1, "Ash", "d", "solid", w=8.0)
    e.text(145.0, y3 - 24.3, f"S17  {v('S17', 'ash')}", va="center")
    e.legend(2, -4.0, ("proc", "liq", "solid", "fuel", "prod", "power"))
    foot = [
        f"Flows in t h$^{{-1}}$ at 20 wt% added plastic, {D * 24:,.0f} dry t d$^{{-1}}$, CO$_2$ captured. R-101 and R-102 are "
        "modelled as one adiabatic block",
        "at 900 °C; E-101 recovers heat as steam. Flags join streams across the sheet. S8, oxidant (95 mol% O$_2$, "
        "rest N$_2$ and Ar);",
        "FG, fuel-gas header to B-301 (S22, FT tail gas and refinery light ends); WW, water to treatment: S11 quench "
        "and scrubber",
        "water (condensate with the HCl and NH$_3$ removed), S20 shift knock-out water, S21 FT reaction water. "
        f"Tar ({c['tar']:.1f}) goes to",
        f"B-301 and H$_2$S ({c['h2s']:.1f}) to sulfur recovery.",
    ]
    for k_, line in enumerate(foot):
        e.text(2, -8.6 - 3.1 * k_, line, color=GREY)
    with open(RES / "Fig1_process_flow_values.csv", "w", newline="", encoding="utf-8") as fh:
        w_ = csv.writer(fh, lineterminator="\n")
        w_.writerow(["stream", "quantity", "value", "unit"])
        for sid, key, val in used:
            w_.writerow(
                [
                    sid,
                    key,
                    f"{val:.12g}",
                    "MW" if key.endswith("_MW") else ("mol/mol" if key == "H2_CO_clean" else "t/h"),
                ]
            )
    _fit_width(e.fig)
    S.save(e.fig, out)


def fig2_system_boundary(out):
    W, H = 183.0, 186.0
    fig = plt.figure(figsize=(W * S.MM, H * S.MM))
    ax = _ax(fig, [0, 0, 1, 1], W, H)
    D_ = (0, (2.4, 1.3))
    ST = (0, (2.6, 1.4))
    LW = 1.3
    import matplotlib.patheffects as pe

    HALO = [pe.Stroke(linewidth=4.5, foreground="white"), pe.Normal()]
    TB, SB, LB = 8.6, 7.6, 8.0

    def bx(x, y, w, h, t, sub="", key="gas", tfs=TB, sfs=SB):
        _, ec, _ = SEC[key]
        ax.add_patch(
            FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.8", fc="white", ec=ec, lw=1.3, zorder=4)
        )
        if sub:
            nt, ns = t.count("\n") + 1, sub.count("\n") + 1
            ht, hs = nt * tfs * 0.42, ns * sfs * 0.42
            gap = (h - ht - hs) / 3
            ax.text(
                x + w / 2,
                y + h - gap - ht / 2,
                t,
                ha="center",
                va="center",
                fontsize=tfs,
                fontweight="bold",
                zorder=5,
                linespacing=1.0,
            )
            ax.text(
                x + w / 2,
                y + gap + hs / 2,
                sub,
                ha="center",
                va="center",
                fontsize=sfs,
                color="#4a4a4a",
                zorder=5,
                linespacing=1.0,
            )
        else:
            ax.text(
                x + w / 2,
                y + h / 2,
                t,
                ha="center",
                va="center",
                fontsize=tfs,
                fontweight="bold",
                zorder=5,
                linespacing=1.0,
            )

    def sec(x, y, w, h, key, title, tx=None):
        fc, _, tc = SEC[key]
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2.2", fc=fc, ec="none", zorder=1))
        if title:
            ax.text(
                x + 2.0 if tx is None else tx,
                y + h - 1.6,
                title,
                ha="left",
                va="top",
                fontsize=FS_SEC,
                fontweight="bold",
                color=tc,
                zorder=2,
            )

    ax.add_patch(
        FancyBboxPatch(
            (22, 64),
            159,
            108,
            boxstyle="round,pad=0,rounding_size=2.5",
            fc="none",
            ec="#1a1a1a",
            lw=1.4,
            ls=(0, (6, 3)),
            zorder=3,
        )
    )
    ax.text(
        157.0,
        173.6,
        "SYSTEM BOUNDARY  ·  well-to-wake",
        ha="right",
        va="bottom",
        fontsize=FS_SEC + 0.4,
        fontweight="bold",
    )
    sec(24, 101, 30, 68, "prep", "WASTE SUPPLY")
    sec(56, 101, 92, 68, "gas", "CONVERSION PLANT", tx=112)
    sec(150, 101, 29, 68, "syn", "FUEL USE")
    sec(24, 67, 30, 31, "util", "INPUTS")
    sec(56, 67, 62, 31, "ccs", "CO₂ TRANSPORT, STORAGE")
    sec(121, 67, 58, 31, "util", "CO-PRODUCTS", tx=141.5)

    bx(26, 142.5, 26, 15, "MSW\ncollection", key="prep")
    bx(26, 108, 26, 22, "Plastic\ncollection,\nsorting", key="prep")
    xs = [58.0, 80.5, 103.0, 125.5]
    wB = 20.5
    yB, hB = 138, 24
    for x0, (t, s_) in zip(
        xs,
        [
            ("Feed\npreparation", "MRF, shred,\ndry"),
            ("Gasifier\n+ ATR", "O₂/steam,\n900 °C"),
            ("Gas\ncleanup", "shift,\nacid-gas\nremoval"),
            ("FT\nsynthesis", "cobalt FT,\nupgrading"),
        ],
    ):
        bx(x0, yB, wB, hB, t, s_, key="gas")
    bx(58.0, 114, 33, 14, "Air separation", "95% O₂", key="util")
    bx(123.0, 112, 23, 17, "Power\nisland", "char, tail gas", key="util")
    bx(151.5, 136, 26, 18, "Jet fuel\ndistribution", key="syn")
    bx(151.5, 106, 26, 18, "Combustion\nin aircraft", key="syn")
    bx(26, 80, 26, 11, "Chemicals,\ncatalysts", key="util", tfs=TB - 0.4)
    bx(26, 69, 26, 9.5, "Grid power\n(if net import)", key="util", tfs=TB - 0.8)
    bx(62.0, 72, 52, 16, "Compression, pipeline,\ngeological injection", key="ccs")
    bx(127.0, 71, 25, 17, "Exported\npower", "displaces grid", key="util")
    bx(155.0, 71, 23, 17, "Naphtha", "co-product", key="util")

    k = L["mat"]
    line(ax, [(2.0, 150.0), (25.8, 150.0)], k, lw=1.9)
    ax.text(2.0, 152.0, "Residual\nMSW", ha="left", va="bottom", fontsize=TB + 0.6, fontweight="bold", linespacing=1.0)
    line(ax, [(2.0, 119.0), (25.8, 119.0)], k, lw=1.9)
    ax.text(2.0, 121.0, "Waste\nplastic", ha="left", va="bottom", fontsize=TB + 0.6, fontweight="bold", linespacing=1.0)
    ax.text(2.0, 117.0, "0–90 wt%\nof feed", ha="left", va="top", fontsize=LB - 0.4, color="#4a4a4a", linespacing=1.0)
    line(ax, [(52.2, 150.0), (57.8, 150.0)], k, lw=LW)
    line(ax, [(52.2, 119.0), (55.5, 119.0), (55.5, 144.0), (57.8, 144.0)], k, lw=LW)
    line(ax, [(xs[0] + wB, 150), (xs[1] - 0.2, 150)], k, lw=LW)
    line(ax, [(xs[1] + wB, 150), (xs[2] - 0.2, 150)], L["syngas"], lw=LW)
    line(ax, [(xs[2] + wB, 150), (xs[3] - 0.2, 150)], L["syngas"], lw=LW)
    line(ax, [(xs[3] + wB, 150), (151.3, 150)], L["fuel"], lw=2.4)
    ax.text(
        164.5,
        155.5,
        "1 MJ jet fuel\n(functional unit)",
        ha="center",
        va="bottom",
        fontsize=LB,
        fontweight="bold",
        color=S.shade(L["fuel"], 0.25),
        linespacing=1.0,
        zorder=6,
    )
    line(ax, [(164.5, 136), (164.5, 124.3)], L["fuel"], lw=2.4)
    line(ax, [(88.0, 128), (88.0, 137.8)], L["o2"], lw=LW)
    ax.text(89.3, 133.0, "O₂", fontsize=LB, va="center", color=L["o2"])
    line(ax, [(97.0, 138), (97.0, 133.0), (128.5, 133.0), (128.5, 129.3)], L["solid"], ls=D_, lw=LW)
    ax.text(99.0, 133.8, "char", fontsize=LB - 0.4, color=S.shade(L["solid"], 0.1), va="bottom")
    ax.plot([113.0, 113.0], [138.0, 89.0], color=L["co2"], lw=2.0, zorder=6, path_effects=HALO, solid_capstyle="butt")
    line(ax, [(113.0, 89.5), (113.0, 88.2)], L["co2"], lw=2.0, z=6)
    ax.text(
        110.5,
        104.5,
        "AGR CO₂\n(vented if\nno capture)",
        fontsize=LB,
        fontweight="bold",
        color=S.shade(L["co2"], 0.25),
        va="center",
        ha="right",
        zorder=7,
    )
    line(ax, [(140.0, 138), (140.0, 129.3)], L["syngas"], ls=(0, (3.2, 1.4)), lw=LW)
    line(ax, [(139.5, 112), (139.5, 88.3)], L["power"], ls=ST, lw=LW)
    line(ax, [(146.0, 144.0), (148.7, 144.0), (148.7, 99.5), (166.5, 99.5), (166.5, 88.3)], L["fuel"], lw=1.1)
    line(ax, [(52.2, 85.5), (55.2, 85.5), (55.2, 104.0), (57.8, 104.0)], L["o2"], lw=1.0)
    ax.text(58.4, 104.0, "to all units", fontsize=LB - 0.4, color="#4a4a4a", style="italic", va="center")
    line(ax, [(62.0, 162.0), (62.0, 180.5)], L["solid"], ls=D_, lw=LW)
    ax.text(63.5, 177.5, "Metals, glass", fontsize=LB, color="#3d3d3d", va="center")
    line(ax, [(177.5, 115.0), (180.3, 115.0), (180.3, 180.5)], L["vent"], lw=LW)
    ax.text(178.8, 177.5, "CO₂ from jet", fontsize=LB, color="#3d3d3d", va="center", ha="right")
    line(ax, [(125.0, 112), (125.0, 56.5)], L["vent"], lw=LW)
    ax.text(126.5, 59.0, "Flue CO₂ (ash to landfill)", fontsize=LB, color="#3d3d3d", va="center", ha="left")
    line(ax, [(88.0, 72), (88.0, 56.5)], L["co2"], lw=2.0)
    ax.text(89.5, 59.0, "Stored CO₂", fontsize=LB, fontweight="bold", color=S.shade(L["co2"], 0.25), va="center")

    ay, ah = 11.0, 42.0
    ax.add_patch(
        FancyBboxPatch(
            (22, ay),
            92,
            ah,
            boxstyle="round,pad=0,rounding_size=2.5",
            fc=S.tint(S.CF["landfill"], 0.93),
            ec=S.CF["landfill"],
            lw=1.1,
            ls=(0, (1.5, 1.5)),
            zorder=1,
        )
    )
    ax.text(
        24.0,
        ay + ah - 1.6,
        "AVOIDED SYSTEM",
        ha="left",
        va="top",
        fontsize=FS_SEC,
        fontweight="bold",
        color=S.shade(S.CF["landfill"], 0.35),
    )
    ax.text(
        24.0,
        ay + ah - 5.6,
        "what the same waste would otherwise become",
        ha="left",
        va="top",
        fontsize=LB - 0.4,
        color=S.shade(S.CF["landfill"], 0.35),
        style="italic",
    )
    cfs = [
        ("landfill", "Landfill", "decay, CH₄\ncapture,\ngas-to-power,\ncarbon stored"),
        ("incineration", "Incineration", "fossil CO₂\nemitted,\npower\nexported"),
        ("us_mix", "US fate mix", "landfill and\nincineration\nin US shares"),
        ("none", "None", "no credit\nfor the\nwaste"),
    ]
    cw, ch, cy = 21.0, 29.0, ay + 2.0
    for i, (key, t, sub) in enumerate(cfs):
        x0 = 23.5 + i * (cw + 1.5)
        col = S.CF[key]
        ax.add_patch(
            FancyBboxPatch(
                (x0, cy), cw, ch, boxstyle="round,pad=0,rounding_size=1.6", fc="white", ec=col, lw=1.3, zorder=4
            )
        )
        ax.add_patch(
            FancyBboxPatch(
                (x0, cy + ch - 6.5), cw, 6.5, boxstyle="round,pad=0,rounding_size=1.6", fc=col, ec=col, lw=1.3, zorder=4
            )
        )
        ax.text(
            x0 + cw / 2,
            cy + ch - 3.25,
            t,
            ha="center",
            va="center",
            fontsize=TB - 0.4,
            fontweight="bold",
            color="white",
            zorder=5,
        )
        ax.text(
            x0 + cw / 2,
            cy + (ch - 6.5) / 2,
            sub,
            ha="center",
            va="center",
            fontsize=LB - 0.6,
            color="#3d3d3d",
            zorder=5,
            linespacing=1.1,
        )
    line(ax, [(19.5, 119.0), (19.5, cy + 12.0), (21.8, cy + 12.0)], S.CF["landfill"], lw=1.1, ls=(0, (1.5, 1.5)))
    line(ax, [(19.5, 150.0), (19.5, 119.0)], S.CF["landfill"], lw=1.1, ls=(0, (1.5, 1.5)), head=False)
    for yy in (150.0, 119.0):
        ax.add_patch(Circle((19.5, yy), 0.9, fc=S.CF["landfill"], ec="none", zorder=5))
    ax.text(
        16.6,
        80.0,
        "same waste, other fate",
        ha="center",
        va="center",
        fontsize=LB - 0.4,
        color=S.shade(S.CF["landfill"], 0.35),
        style="italic",
        rotation=90,
    )
    rx, rw = 116.0, 65.0
    ax.add_patch(
        FancyBboxPatch(
            (rx, ay), rw, ah, boxstyle="round,pad=0,rounding_size=2.5", fc="#f2f4f7", ec="#c8c8c8", lw=0.8, zorder=1
        )
    )
    ax.text(rx + 2.0, ay + ah - 1.6, "ACCOUNTING APPLIED", ha="left", va="top", fontsize=FS_SEC, fontweight="bold")
    rules = [
        ("Physical", "#4a4a4a", "avoided system\ncredited;\nbiogenic CO₂\nstorage\ncredited"),
        ("CORSIA", S.CORSIA_DEF, "landfill\ncredit only;\nbiogenic CO₂\nstorage not\ncredited"),
        ("EU", "#2f6f8a", "split by input\nenergy:\nbiofuel 65%,\nrecycled\ncarbon 70%"),
    ]
    rcw = 19.5
    for i, (t, col, sub) in enumerate(rules):
        x0 = rx + 1.5 + i * (rcw + 1.5)
        ax.add_patch(
            FancyBboxPatch(
                (x0, cy), rcw, ch + 4.0, boxstyle="round,pad=0,rounding_size=1.6", fc="white", ec=col, lw=1.3, zorder=4
            )
        )
        ax.add_patch(
            FancyBboxPatch(
                (x0, cy + ch + 4.0 - 6.5),
                rcw,
                6.5,
                boxstyle="round,pad=0,rounding_size=1.6",
                fc=col,
                ec=col,
                lw=1.3,
                zorder=4,
            )
        )
        ax.text(
            x0 + rcw / 2,
            cy + ch + 4.0 - 3.25,
            t,
            ha="center",
            va="center",
            fontsize=TB - 0.4,
            fontweight="bold",
            color="white",
            zorder=5,
        )
        ax.text(
            x0 + rcw / 2,
            cy + (ch + 4.0 - 6.5) / 2,
            sub,
            ha="center",
            va="center",
            fontsize=LB - 0.6,
            color="#3d3d3d",
            zorder=5,
            linespacing=1.1,
        )

    rows = [
        [
            ("Waste, feed", L["mat"], "-"),
            ("Syngas", L["syngas"], "-"),
            ("Fuels", L["fuel"], "-"),
            ("CO₂ to storage", L["co2"], "-"),
        ],
        [
            ("Electricity", L["power"], ST),
            ("Oxygen, chemicals", L["o2"], "-"),
            ("Solids", L["solid"], D_),
            ("Emission to air", L["vent"], "-"),
        ],
    ]
    _legend_rows(ax, rows, 6.6, 4.8, fs=LB)
    _fit_width(fig, scale_all=True)
    S.save(fig, out)
