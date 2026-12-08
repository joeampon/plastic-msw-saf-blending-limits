import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import figstyle as S
from figdata import FIG, LFS, MC, MC_CASES, MIX, SCN, THR, US, US14, env
from wsaf import envelope as ev


def sfig3():
    order = [
        ("base", "Central case"),
        ("lf_ipcc", "IPCC bulk decay (DOC$_f$ 0.5)"),
        ("lf_minimal", "Minimal gas collection"),
        ("lf_active", "Active gas collection"),
        ("lf_nostorage", "Landfill carbon storage not counted"),
        ("lf_storage_allC", "All undecomposed biogenic C stored"),
        ("lf_nopower", "No power from landfill gas"),
        ("lf_dumpsite", "Unmanaged dumpsite"),
    ]
    M_ = np.zeros((len(order), len(S.ARCHS)))
    STT = np.empty_like(M_, dtype=object)
    for i, (k, _) in enumerate(order):
        for j, a in enumerate(S.ARCHS):
            r = LFS[(LFS.scenario == k) & (LFS.archetype == a)].iloc[0]
            M_[i, j], STT[i, j] = r.x_star * 100, r.status
    base = env(US, "CI_landfill", "50%", True)
    if abs(M_[0, 0] - base.x_star * 100) >= 0.6:
        raise RuntimeError(f"landfill_sensitivity.csv and envelope.csv disagree: {M_[0, 0]} vs {100 * base.x_star}")
    fig = plt.figure(figsize=(S.W2, 82 * S.MM))
    ax = fig.add_axes([0.32, 0.03, 0.56, 0.8])
    cax = fig.add_axes([0.91, 0.06, 0.013, 0.62])
    im = ax.imshow(M_, cmap=S.SEQ, vmin=0, vmax=50, aspect="auto")
    for i in range(M_.shape[0]):
        for j in range(M_.shape[1]):
            v, st = M_[i, j], STT[i, j]
            colr = "white" if v > 27 else (S.MUTED if st == "none" else S.INK)
            ax.text(
                j,
                i,
                "–" if st == "none" else ("<1" if v < 1 else f"{v:.0f}"),
                ha="center",
                va="center",
                fontsize=S.FS_S,
                color=colr,
                fontweight="normal" if st == "none" else "bold",
            )
            if st == "chlorine":
                ax.text(j + 0.38, i - 0.36, "Cl", ha="right", va="top", fontsize=S.FS_XS, color=colr)
    for k in range(1, M_.shape[1]):
        ax.axvline(k - 0.5, color="white", lw=1.3 if k != 2 else 4.0)
    for k in range(1, M_.shape[0]):
        ax.axhline(k - 0.5, color="white", lw=1.3 if k != 1 else 4.0)
    ax.set_yticks(range(len(order)), [v[1] for v in order], fontsize=S.FS_XS)
    ax.set_xticks([])
    S.clean_heat(ax)
    for j, a in enumerate(S.ARCHS):
        ax.text(
            j,
            -0.58,
            S.ARCH_TICK[a],
            ha="center",
            va="bottom",
            fontsize=S.FS_XS - 0.3,
            color=S.INK2,
            linespacing=1.0,
            clip_on=False,
        )
    for lo, hi, lab in ((-0.45, 1.45, "US residual"), (1.55, 5.45, "Income group")):
        ax.plot([lo, hi], [-1.55, -1.55], color=S.MUTED, lw=0.55, clip_on=False)
        ax.text((lo + hi) / 2, -1.62, lab, ha="center", va="bottom", fontsize=S.FS_XS, color=S.INK2, clip_on=False)
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.set_label("Blending limit (wt% plastic)", fontsize=S.FS_S)
    cb.ax.tick_params(labelsize=S.FS_XS, length=1.8)
    fig.text(
        0.015,
        0.985,
        "Blending limit at 50% below 89 g CO₂e MJ⁻¹: landfill counterfactual, CO₂ capture, US resin mix",
        fontsize=S.FS,
        va="top",
        ha="left",
        fontweight="bold",
    )
    S.save(fig, FIG / "SFig3_landfill_sensitivity")


def p_comply(arch, ccs, key, target):
    i = MC_CASES.index(f"{arch}|{MIX}|{ccs}")
    ci = MC[key][:, i, :]
    cl = MC["Cl"][:, i, :]
    thr = MC[f"thr_{target}"][:, None]
    clm = MC["clmax"][:, None]
    return MC["x"] * 100, ((ci <= thr) & (cl <= clm)).mean(axis=0)


def sfig2():
    fig, axs = plt.subplots(2, 3, figsize=(S.W2, 110 * S.MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.175, right=0.75, top=0.86, bottom=0.11, wspace=0.16, hspace=0.36)
    cols = [
        ("CI_landfill", "Physical,\nlandfill"),
        ("CI_us_mix", "Physical,\nUS fate mix"),
        ("corsia", "CORSIA\nthreshold"),
    ]
    for r, arch in enumerate((US, US14)):
        for c, (key, title) in enumerate(cols):
            ax = axs[r, c]
            ax.axhline(90, color=S.MUTED, lw=0.55, ls=(0, (3, 2)))
            if key == "corsia":
                for k2, ls_ in (("corsia_actual_lec", "-"), ("corsia_actual_lec_biocredit", (0, (3.5, 1.6)))):
                    x, pr = p_comply(arch, True, k2, "CORSIA 10%")
                    ax.plot(x, pr * 100, color=S.CAP[True], lw=1.4, ls=ls_)
            else:
                for t in ev.TARGETS:
                    x, pr = p_comply(arch, True, key, t)
                    ax.plot(x, pr * 100, color=S.TGT[t], lw=1.4)
            ax.set_xlim(0, 60)
            ax.set_ylim(-3, 103)
            S.hgrid(ax)
            if r == 0:
                ax.set_title(title, fontsize=S.FS, loc="left")
            if c == 0:
                ax.set_ylabel("Share of draws meeting\ntarget and Cl cap (%)")
                ax.text(
                    -0.66,
                    0.5,
                    S.BASE_SHORT[arch],
                    transform=ax.transAxes,
                    rotation=90,
                    ha="center",
                    va="center",
                    fontsize=S.FS,
                    color=S.BASE[arch],
                    fontweight="bold",
                )
            if r == 1:
                ax.set_xlabel("Added plastic (wt%)")
    axs[0, 2].text(59, 91.5, "90%", fontsize=S.FS_XS, color=S.MUTED, ha="right", va="bottom")
    h = [Line2D([], [], color=S.TGT[t], lw=1.6, label=S.TGT_LAB[t]) for t in ev.TARGETS]
    fig.legend(
        handles=h,
        loc="upper left",
        bbox_to_anchor=(0.765, 0.9),
        fontsize=S.FS_XS - 0.3,
        title="Physical CI target\n(g CO₂e MJ⁻¹)",
        title_fontsize=S.FS_XS,
        alignment="left",
    )
    h2 = [
        Line2D([], [], color=S.CAP[True], lw=1.6, label="central reading: biogenic\nCO₂ not credited"),
        Line2D([], [], color=S.CAP[True], lw=1.6, ls=(0, (3.5, 1.6)), label="stored biogenic\nCO₂ credited"),
    ]
    fig.legend(
        handles=h2,
        loc="upper left",
        bbox_to_anchor=(0.765, 0.47),
        fontsize=S.FS_XS - 0.3,
        title=f"CORSIA threshold\n({THR['CORSIA 10%']:.1f} g CO₂e MJ⁻¹)",
        title_fontsize=S.FS_XS,
        alignment="left",
    )
    for k, ax in enumerate(axs.flat):
        bb = ax.get_position()
        S.panel_at(fig, bb.x0 - (0.065 if k % 3 == 0 else 0.035), bb.y1 + 0.06, "abcdef"[k])
    S.save(fig, FIG / "SFig2_target_probability")


def fig7():
    panels = [
        ("CI_us_mix", "Physical, US fate mix\n50% below 89"),
        ("CI_landfill", "Physical, landfill\n50% below 89"),
        ("corsia_actual_landfill", f"CORSIA threshold\nactual value, {THR['CORSIA 10%']:.1f}"),
    ]
    keys = [k for k in SCN.scenario.unique() if k != "base"]
    lab = {
        k: v.replace("CH4", "CH$_4$").replace("DOCf", "DOC$_f$").replace("bio-C", "biogenic C")
        for k, v in zip(SCN.scenario, SCN.label)
    }

    def delta(k):
        out = []
        for m, _ in panels:
            b = SCN[(SCN.scenario == "base") & (SCN.archetype == US) & (SCN.method == m)].x_star.iloc[0]
            v = SCN[(SCN.scenario == k) & (SCN.archetype == US) & (SCN.method == m)].x_star.iloc[0]
            out.append(abs(v - b))
        return max(out)

    keys.sort(key=delta, reverse=True)
    fig, axs = plt.subplots(1, 3, figsize=(S.W2, 135 * S.MM), sharey=True)
    fig.subplots_adjust(left=0.37, right=0.985, top=0.82, bottom=0.1, wspace=0.14)
    y = np.arange(len(keys))
    for ax, (m, title) in zip(axs, panels):
        for k in range(len(keys)):
            if k % 2 == 0:
                ax.axhspan(k - 0.5, k + 0.5, color=S.PAPER, lw=0, zorder=0)
        for arch, dy in ((US, -0.16), (US14, 0.16)):
            b = SCN[(SCN.scenario == "base") & (SCN.archetype == arch) & (SCN.method == m)].x_star.iloc[0] * 100
            ax.axvline(b, color=S.tint(S.BASE[arch], 0.4), lw=0.7, zorder=1)
            for i, k in enumerate(keys):
                r = SCN[(SCN.scenario == k) & (SCN.archetype == arch) & (SCN.method == m)].iloc[0]
                v = r.x_star * 100
                ax.plot([b, v], [i + dy] * 2, color=S.tint(S.BASE[arch], 0.45), lw=1.0, zorder=2)
                if r.status == "none":
                    ax.plot(0, i + dy, "x", ms=4.6, color=S.BASE[arch], mew=1.2, zorder=3)
                else:
                    ax.plot(
                        v,
                        i + dy,
                        "o" if r.status != "chlorine" else "s",
                        ms=4.4,
                        color=S.BASE[arch],
                        mec="white",
                        mew=0.5,
                        zorder=3,
                    )
        ax.set_title(title, fontsize=S.FS_XS, loc="left")
        ax.set_xlim(-2, 50)
        S.vgrid(ax)
        if ax is axs[1]:
            ax.set_xlabel("Blending limit (wt% plastic)")
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    SHORT = {
        "cl_org_low": "Cl of non-plastic MSW 0.24 wt%",
        "cl_org_high": "Cl of non-plastic MSW 0.83 wt%",
        "gas_commercial": "Gasifier calibrated to commercial plant",
        "lf_storage_allC": "Landfill: all undecomposed biogenic C stored",
        "hv_inert": "MSW HHV 11.6 MJ kg⁻¹ (more fines)",
        "hv_wet": "MSW HHV 11.6 MJ kg⁻¹ (wetter, more fines)",
        "grid_clean": "Clean grid (0.10 kg CO₂e kWh⁻¹)",
        "grid_coal": "Coal-heavy grid (0.70 kg CO₂e kWh⁻¹)",
        "lf_dumpsite": "Unmanaged dumpsite (MCF 0.8)",
    }
    nice = lambda k: re.sub(r"(\d) %", r"\1%", SHORT.get(k, lab[k]).replace("CO2", "CO₂").replace(" -", " −"))
    axs[0].set_yticks(y, [nice(k) for k in keys], fontsize=S.FS_XS)
    fig.text(
        0.5,
        0.005,
        "All cases with CO$_2$ capture and the US resin mix; one setting changed at a time from the central case.",
        fontsize=S.FS_XS,
        color=S.INK2,
        ha="center",
        va="bottom",
    )
    axs[0].set_ylim(len(keys) - 0.5, -0.5)
    h = [Line2D([], [], color=S.BASE[a], marker="o", ms=4.4, lw=1.0, label=S.BASE_SHORT[a]) for a in (US, US14)]
    h += [
        Line2D([], [], color=S.INK2, marker="s", ms=4.4, ls="", label="chlorine cap binds"),
        Line2D([], [], color=S.INK2, marker="x", ms=4.6, mew=1.2, ls="", label="MSW alone misses the target"),
        (
            Line2D([], [], color=S.tint(S.BASE[US], 0.4), lw=0.9),
            Line2D([], [], color=S.tint(S.BASE[US14], 0.4), lw=0.9),
        ),
    ]
    from matplotlib.legend_handler import HandlerTuple

    labs = [x.get_label() for x in h[:-1]] + ["central case (each baseline)"]
    fig.legend(
        h, labs, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.3)}, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=S.FS_XS - 0.3, columnspacing=1.0
    )
    for k, l in enumerate("abc"):
        bb = axs[k].get_position()
        S.panel_at(fig, bb.x0 - 0.03, bb.y1 + 0.07, l)
    S.save(fig, FIG / "Fig7_scenarios")


if __name__ == "__main__":
    import diagrams
    import nefigs

    FIGURES = {
        "fig1": lambda: diagrams.fig1_process_flow(FIG / "Fig1_process_flow"),
        "fig2": lambda: diagrams.fig2_system_boundary(FIG / "Fig2_system_boundary"),
        **nefigs.FIGS,
        "fig7": fig7,
        "sfig1": nefigs.sfig1,
        "sfig2": sfig2,
        "sfig3": sfig3,
    }
    which = [w.lower() for w in sys.argv[1:]] or list(FIGURES)
    unknown = [w for w in which if w not in FIGURES]
    if unknown:
        raise SystemExit(f"Unknown figure name(s): {', '.join(unknown)}; choose from {', '.join(FIGURES)}")
    for w in which:
        FIGURES[w]()
        print("done", w, flush=True)
