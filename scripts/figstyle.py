from pathlib import Path
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, to_rgb

FONT_DIR = Path(__file__).resolve().parents[1] / "fonts"
MM = 1 / 25.4
W2 = 183 * MM

INK, INK2, MUTED, PAPER = "#1a1a1a", "#3d3d3d", "#7f7f7f", "#f2f4f7"
FS, FS_S, FS_XS = 9.5, 9.0, 8.5

CF = {"none": "#5b6b7c", "landfill": "#e9a23b", "incineration": "#1ca37b", "us_mix": "#2b7bba"}
CF_LAB = {
    "none": "No counterfactual",
    "landfill": "Otherwise landfilled",
    "incineration": "Otherwise incinerated",
    "us_mix": "US fate mix",
}
BASE = {"us_residual_2018": "#1f5fa6", "us_residual_2018_14C": "#d6609a"}
BASE_SHORT = {"us_residual_2018": "EPA material flow", "us_residual_2018_14C": "¹⁴C-anchored"}
BASE_LAB = {"us_residual_2018": "EPA material-flow baseline", "us_residual_2018_14C": "¹⁴C-anchored baseline"}
CAP = {False: "#9aa0a6", True: "#13958f"}
CORSIA_DEF = "#7b52ab"
TGT = {"CORSIA 10%": "#9ecae1", "50%": "#4a98c9", "EU 65%": "#1f5fa6", "EU 70%": "#0b2c5a"}
TGT_LAB = {"CORSIA 10%": "10% below 89", "50%": "50% below 89", "EU 65%": "65% below 94", "EU 70%": "70% below 94"}
TARGET_LAB = {
    "CORSIA 10%": "10%\nbelow 89",
    "50%": "50%\nbelow 89",
    "EU 65%": "65%\nbelow 94",
    "EU 70%": "70%\nbelow 94",
}

POLY = ["PE", "PS", "PET", "us_residual_2018", "PVC"]
POLY_LAB = {
    "PE": "PE, PP",
    "PP": "PP",
    "PS": "PS",
    "PET": "PET",
    "PVC": "PVC",
    "us_residual_2018": "US resin mix",
    "BluC_MPW": "Sorting reject",
}
POLY_COL = {
    "PE": "#e0742a",
    "PP": "#e0742a",
    "PS": "#d888b5",
    "PET": "#7aa84a",
    "PVC": "#9aa0a6",
    "us_residual_2018": "#2b7bba",
}

ARCHS = ["us_residual_2018", "us_residual_2018_14C", "waw3_HIC", "waw3_UMIC", "waw3_LMIC", "waw3_LIC"]
ARCH_LAB = {
    "us_residual_2018": "US residual (EPA)",
    "us_residual_2018_14C": "US residual (¹⁴C)",
    "waw3_HIC": "High income",
    "waw3_UMIC": "Upper-middle income",
    "waw3_LMIC": "Lower-middle income",
    "waw3_LIC": "Low income",
}
ARCH_TICK = {
    "us_residual_2018": "EPA",
    "us_residual_2018_14C": "¹⁴C",
    "waw3_HIC": "High",
    "waw3_UMIC": "Upper-\nmiddle",
    "waw3_LMIC": "Lower-\nmiddle",
    "waw3_LIC": "Low",
}

SEQ = LinearSegmentedColormap.from_list(
    "tealblue", ["#f7fbfd", "#d8eef3", "#a9dbe6", "#6fc0d6", "#3aa0c6", "#2b7bba", "#215a9c", "#1a3f78", "#10264d"]
)


def tint(c, f):
    r, g, b = to_rgb(c)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def shade(c, f=0.3):
    r, g, b = to_rgb(c)
    return (r * (1 - f), g * (1 - f), b * (1 - f))


def setup():
    fm = font_manager.fontManager
    fm.ttflist = [f for f in fm.ttflist if f.name != "Liberation Sans"]
    for f in sorted(FONT_DIR.glob("*.ttf")):
        fm.addfont(str(f))
    if hasattr(fm, "_findfont_cached"):
        fm._findfont_cached.cache_clear()
    try:
        import matplotlib._mathtext as _mt

        _mt.SHRINK_FACTOR = 0.8
    except ImportError:
        pass
    mpl.rcParams.update(
        {
            "font.family": ["Liberation Sans", "DejaVu Sans"],
            "font.size": FS,
            "axes.titlesize": FS + 0.4,
            "axes.titleweight": "bold",
            "axes.labelsize": FS,
            "axes.labelweight": "normal",
            "xtick.labelsize": FS_S,
            "ytick.labelsize": FS_S,
            "legend.fontsize": FS_XS,
            "axes.linewidth": 0.8,
            "axes.edgecolor": "#262626",
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": "#262626",
            "ytick.color": "#262626",
            "xtick.labelcolor": INK,
            "ytick.labelcolor": INK,
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "xtick.major.size": 3.5,
            "ytick.major.size": 3.5,
            "xtick.major.pad": 2.5,
            "ytick.major.pad": 2.5,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "grid.color": "#e6e6e6",
            "grid.linewidth": 0.6,
            "lines.linewidth": 1.8,
            "lines.markersize": 5,
            "lines.solid_capstyle": "round",
            "lines.dash_capstyle": "round",
            "patch.linewidth": 0,
            "errorbar.capsize": 2.5,
            "legend.frameon": True,
            "legend.framealpha": 0.95,
            "legend.edgecolor": "#c8c8c8",
            "legend.fancybox": True,
            "legend.borderpad": 0.45,
            "legend.handlelength": 1.6,
            "legend.handletextpad": 0.5,
            "legend.borderaxespad": 0.4,
            "legend.labelspacing": 0.35,
            "legend.columnspacing": 1.1,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "savefig.dpi": 600,
            "figure.dpi": 150,
            "axes.titlepad": 6,
            "axes.labelpad": 3,
            "mathtext.default": "regular",
            "axes.unicode_minus": True,
        }
    )


def panel_at(fig, x, y, letter):
    fig.text(x, y, letter, fontsize=13, fontweight="bold", va="top", ha="left", color=INK)


def hgrid(ax):
    ax.yaxis.grid(True, color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)


def vgrid(ax):
    ax.xaxis.grid(True, color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)


def clean_heat(ax):
    ax.tick_params(length=0, pad=2.5)
    for sp in ax.spines.values():
        sp.set_visible(False)


DPI = 1200


def save(fig, path):
    fig.savefig(str(path) + ".pdf", metadata={"CreationDate": None})
    fig.savefig(str(path) + ".png", dpi=DPI)
    plt.close(fig)
