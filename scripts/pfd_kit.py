import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle

MM = 1 / 25.4
INK, GREY, FILL, LW = "#1d1d1b", "#6d6c68", "#ffffff", 0.85
COLS = {
    "proc": "#1d1d1b",
    "liq": "#1f5fa8",
    "fuel": "#c4502b",
    "solid": "#7b5b3a",
    "prod": "#1d1d1b",
    "power": "#1f5fa8",
}
LSTY = {"proc": "-", "liq": "-", "fuel": "-", "solid": (0, (4, 1.8)), "prod": "-", "power": (0, (2.2, 1.6))}
LWS = {"proc": 0.85, "liq": 0.85, "fuel": 0.85, "solid": 0.85, "prod": 1.8, "power": 0.85}
NAMES = {
    "proc": "Process gas, material",
    "liq": "Liquid, water",
    "fuel": "Fuel gas",
    "solid": "Solids",
    "prod": "Product",
    "power": "Electricity",
}
FS_TAG, FS_NAME, FS_TXT, FS_FLAG = 8.0, 7.4, 7.2, 7.0


class PFD:
    def __init__(self, w, h, ybot=0.0):
        self.w, self.h = w, h
        self.fig = plt.figure(figsize=(w * MM, (h - ybot) * MM))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(ybot, h)
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def _poly(self, pts, z=3, lw=LW):
        self.ax.add_patch(Polygon(pts, closed=True, fc=FILL, ec=INK, lw=lw, zorder=z, joinstyle="round"))

    @staticmethod
    def _capsule(x, y, w, h, hh, n=28):
        t = np.linspace(0, np.pi, n)
        top = [(x + w / 2 + (w / 2) * np.cos(a), y + h - hh + hh * np.sin(a)) for a in t]
        bot = [(x + w / 2 - (w / 2) * np.cos(a), y + hh - hh * np.sin(a)) for a in t]
        return top + bot

    @staticmethod
    def ports(x, y, w, h):
        return dict(
            l=(x, y + h / 2), r=(x + w, y + h / 2), t=(x + w / 2, y + h), b=(x + w / 2, y), c=(x + w / 2, y + h / 2)
        )

    def tag(self, x, y, tg, name=None, ha="center", va="bottom"):
        n = name.count("\n") + 1 if name else 0
        lh_t, lh_n = 3.5, 2.95
        if va == "top":
            if tg:
                self.ax.text(x, y, tg, fontsize=FS_TAG, fontweight="bold", ha=ha, va="top", color=INK, zorder=7)
            if name:
                self.ax.text(
                    x,
                    y - (lh_t if tg else 0),
                    name,
                    fontsize=FS_NAME,
                    ha=ha,
                    va="top",
                    color=INK,
                    zorder=7,
                    linespacing=1.05,
                )
        elif va == "bottom":
            if name:
                self.ax.text(x, y, name, fontsize=FS_NAME, ha=ha, va="bottom", color=INK, zorder=7, linespacing=1.05)
            if tg:
                self.ax.text(
                    x,
                    y + (n * lh_n + 0.2 if name else 0),
                    tg,
                    fontsize=FS_TAG,
                    fontweight="bold",
                    ha=ha,
                    va="bottom",
                    color=INK,
                    zorder=7,
                )
        else:
            tot = (lh_t if tg else 0) + n * lh_n
            y0 = y + tot / 2
            if tg:
                self.ax.text(x, y0, tg, fontsize=FS_TAG, fontweight="bold", ha=ha, va="top", color=INK, zorder=7)
            if name:
                self.ax.text(
                    x,
                    y0 - (lh_t if tg else 0),
                    name,
                    fontsize=FS_NAME,
                    ha=ha,
                    va="top",
                    color=INK,
                    zorder=7,
                    linespacing=1.05,
                )

    def vessel(self, x, y, w, h, kind="plain"):
        hh = min(w * 0.28, 3.2)
        self._poly(self._capsule(x, y, w, h, hh))
        if kind == "fluid":
            by0, by1 = y + h * 0.18, y + h * 0.5
            rs = np.random.RandomState(7)
            n = int(w * (by1 - by0) * 0.9)
            self.ax.scatter(
                x + 1.0 + rs.rand(n) * (w - 2.0),
                by0 + 0.6 + rs.rand(n) * (by1 - by0 - 0.6),
                s=0.6,
                color=INK,
                lw=0,
                zorder=4,
            )
            self.ax.plot([x + 0.6, x + w - 0.6], [by0, by0], color=INK, lw=0.55, ls=(0, (2, 1.2)), zorder=4)
        elif kind == "cat":
            self.ax.add_patch(
                Rectangle(
                    (x + 0.6, y + h * 0.3), w - 1.2, h * 0.4, fill=False, ec=INK, lw=0.55, hatch="/////", zorder=4
                )
            )
        elif kind == "tubes":
            for k in range(5):
                xx = x + w * (0.2 + 0.15 * k)
                self.ax.plot([xx, xx], [y + h * 0.2, y + h * 0.8], color=INK, lw=0.5, zorder=4)
            for yy in (y + h * 0.2, y + h * 0.8):
                self.ax.plot([x, x + w], [yy, yy], color=INK, lw=0.5, zorder=4)
        return self.ports(x, y, w, h)

    def column(self, x, y, w, h, trays=8):
        hh = min(w * 0.28, 3.2)
        self._poly(self._capsule(x, y, w, h, hh))
        for i in range(trays):
            yy = y + hh + 1.4 + (h - 2 * hh - 2.8) * i / max(trays - 1, 1)
            xa, xb = (x + 0.9, x + w * 0.72) if i % 2 == 0 else (x + w * 0.28, x + w - 0.9)
            self.ax.plot([xa, xb], [yy, yy], color=INK, lw=0.55, zorder=4)
        return self.ports(x, y, w, h)

    def compressor(self, x, y, w, h, flip=False):
        if not flip:
            self._poly([(x, y + h * 0.16), (x + w, y), (x + w, y + h), (x, y + h * 0.84)])
        else:
            self._poly([(x, y), (x + w, y + h * 0.16), (x + w, y + h * 0.84), (x, y + h)])
        return self.ports(x, y, w, h)

    def turbine(self, x, y, w, h, gen=True):
        self._poly([(x, y + h * 0.16), (x + w, y), (x + w, y + h), (x, y + h * 0.84)])
        p = self.ports(x, y, w, h)
        if gen:
            r = h * 0.36
            cx = x + w + 1.4 + r
            self.ax.plot([x + w, cx - r], [y + h / 2] * 2, color=INK, lw=LW, zorder=3)
            self.ax.add_patch(Circle((cx, y + h / 2), r, fc=FILL, ec=INK, lw=LW, zorder=3))
            self.ax.text(cx, y + h / 2, "G", fontsize=FS_NAME, fontweight="bold", ha="center", va="center", zorder=4)
            p["gen"] = (cx + r, y + h / 2)
        return p

    def drum(self, x, y, w, h, rotary=True):
        e = h / 2
        t = np.linspace(-np.pi / 2, np.pi / 2, 18)
        pts = [(x + w - e * 0.6 + e * 0.6 * np.cos(a), y + h / 2 + (h / 2) * np.sin(a)) for a in t] + [
            (x + e * 0.6 - e * 0.6 * np.cos(a), y + h / 2 - (h / 2) * np.sin(a)) for a in t
        ]
        self._poly(pts)
        if rotary:
            for f in np.linspace(0.22, 0.78, 4):
                self.ax.plot(
                    [x + w * (f - 0.05), x + w * (f + 0.05)], [y + h * 0.2, y + h * 0.8], color=INK, lw=0.55, zorder=4
                )
            for f in (0.22, 0.78):
                self.ax.plot([x + w * f - 1.6, x + w * f + 1.6], [y - 0.5, y - 0.5], color=INK, lw=0.7, zorder=4)
        return self.ports(x, y, w, h)

    def conveyor(self, x, y, w, h):
        e = h / 2
        self.ax.add_patch(Rectangle((x + e, y), w - 2 * e, h, fc=FILL, ec="none", zorder=3))
        self.ax.plot([x + e, x + w - e], [y, y], color=INK, lw=LW, zorder=4)
        self.ax.plot([x + e, x + w - e], [y + h, y + h], color=INK, lw=LW, zorder=4)
        for cx in (x + e, x + w - e):
            self.ax.add_patch(Circle((cx, y + e), e, fc=FILL, ec=INK, lw=LW, zorder=4))
            self.ax.add_patch(Circle((cx, y + e), e * 0.18, fc=INK, ec="none", zorder=5))
        return self.ports(x, y, w, h)

    def crusher(self, x, y, w, h):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=FILL, ec=INK, lw=LW, zorder=3))
        for cx in (x + w * 0.32, x + w * 0.68):
            self.ax.add_patch(Circle((cx, y + h / 2), h * 0.26, fc=FILL, ec=INK, lw=0.55, zorder=4))
            for a in np.linspace(0, 2 * np.pi, 7)[:-1]:
                self.ax.plot(
                    [cx + h * 0.26 * np.cos(a), cx + h * 0.36 * np.cos(a)],
                    [y + h / 2 + h * 0.26 * np.sin(a), y + h / 2 + h * 0.36 * np.sin(a)],
                    color=INK,
                    lw=0.5,
                    zorder=4,
                )
        return self.ports(x, y, w, h)

    def boiler(self, x, y, w, h):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=FILL, ec=INK, lw=LW, zorder=3))
        for k in range(4):
            yy = y + h * (0.58 + 0.09 * k)
            xs = np.linspace(x + w * 0.12, x + w * 0.88, 9)
            self.ax.plot(xs, [yy + (0.6 if i % 2 else -0.6) for i in range(9)], color=INK, lw=0.5, zorder=4)
        fx, fy, fw, fh = x + w / 2, y + h * 0.1, w * 0.17, h * 0.34
        t = np.linspace(0, 1, 30)
        left = [(fx - fw * np.sin(np.pi * u) * (1 - 0.35 * u), fy + fh * u) for u in t]
        right = [(fx + fw * np.sin(np.pi * u) * (1 - 0.35 * u) * 0.85, fy + fh * u) for u in t[::-1]]
        self.ax.add_patch(Polygon(left + right, closed=True, fc=FILL, ec=INK, lw=0.55, zorder=4))
        self.ax.plot([fx - w * 0.25, fx + w * 0.25], [fy, fy], color=INK, lw=0.7, zorder=4)
        return self.ports(x, y, w, h)

    def tank(self, x, y, w, h):
        self._poly([(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h + w * 0.16), (x, y + h)])
        return dict(
            l=(x, y + h / 2),
            r=(x + w, y + h / 2),
            t=(x + w / 2, y + h + w * 0.16),
            b=(x + w / 2, y),
            c=(x + w / 2, y + h / 2),
        )

    def stream(self, pts, kind="proc", arrow=True, z=2):
        c, ls, lw = COLS[kind], LSTY[kind], LWS[kind]
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=c, ls=ls, lw=lw, zorder=z, solid_capstyle="butt", solid_joinstyle="miter")
        if arrow:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            d = np.array([x1 - x0, y1 - y0], float)
            d /= np.hypot(*d)
            n = np.array([-d[1], d[0]])
            L, Wd = (2.4, 1.0) if kind != "prod" else (2.8, 1.3)
            base = np.array([x1, y1]) - d * L
            self.ax.add_patch(
                Polygon(
                    [(x1, y1), tuple(base + n * Wd), tuple(base - n * Wd)],
                    closed=True,
                    fc=c,
                    ec=c,
                    lw=0.3,
                    zorder=z + 1,
                )
            )

    def text(self, x, y, s, ha="left", va="center", fs=FS_TXT, color=INK, bold=False, italic=False):
        self.ax.text(
            x,
            y,
            s,
            fontsize=fs,
            ha=ha,
            va=va,
            color=color,
            zorder=8,
            linespacing=1.1,
            fontweight="bold" if bold else "normal",
            style="italic" if italic else "normal",
        )

    def flag(self, x, y, text, direction="r", kind="proc", w=None):
        h = 3.8
        w = w or max(7.0, 3.0 + len(text) * 1.45)
        c = COLS[kind]
        if direction == "r":
            pts = [(x, y - h / 2), (x + w - 1.4, y - h / 2), (x + w, y), (x + w - 1.4, y + h / 2), (x, y + h / 2)]
            tx, ty = x + (w - 1.4) / 2, y
        elif direction == "l":
            pts = [(x, y), (x + 1.4, y - h / 2), (x + w, y - h / 2), (x + w, y + h / 2), (x + 1.4, y + h / 2)]
            tx, ty = x + 1.4 + (w - 1.4) / 2, y
        elif direction == "u":
            pts = [(x - w / 2, y - 5.6), (x - w / 2, y - 1.6), (x, y), (x + w / 2, y - 1.6), (x + w / 2, y - 5.6)]
            tx, ty = x, y - 3.5
        else:
            pts = [(x - w / 2, y + 5.6), (x - w / 2, y + 1.6), (x, y), (x + w / 2, y + 1.6), (x + w / 2, y + 5.6)]
            tx, ty = x, y + 3.5
        self.ax.add_patch(Polygon(pts, closed=True, fc="white", ec=c, lw=0.7, zorder=6))
        self.ax.text(tx, ty, text, fontsize=FS_FLAG, color=c, ha="center", va="center", zorder=7, fontweight="bold")
        return w

    def legend(self, x, y, items, fs=FS_TXT):
        cx = x
        for k in items:
            self.ax.plot([cx, cx + 6.5], [y, y], color=COLS[k], ls=LSTY[k], lw=LWS[k], zorder=3)
            self.ax.text(cx + 8.0, y, NAMES[k], fontsize=fs, ha="left", va="center", color=INK)
            cx += 8.0 + len(NAMES[k]) * 1.38 + 5.0
        return cx
