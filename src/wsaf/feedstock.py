from __future__ import annotations
from dataclasses import dataclass
from scipy.optimize import brentq
from .constants import ATOMIC_MASS as AM, H2O_VAP_25C
from . import params

ELEMENTS = ("C", "H", "O", "N", "S", "Cl", "ash")

_OV: dict = {}


def load_feed_params(overrides: dict | None = None) -> dict:
    p = {}
    for r in params.load("feed"):
        p[r["name"]] = float(r["value"])
        params.note_use("feed", r, "name")
    if overrides:
        p.update(overrides)
    return p


def set_overrides(fp: dict | None) -> None:
    global _OV
    base = {r["name"]: float(r["value"]) for r in params.load("feed")}
    _OV = {
        k: float(v)
        for k, v in (fp or {}).items()
        if (k in base and abs(float(v) - base[k]) > 1e-12)
        or (k not in base and (k.endswith(".Cl") or (k.startswith("msw.") and k.endswith("_factor"))))
    }


def _ovkey():
    return tuple(sorted(_OV.items()))


@dataclass(frozen=True, eq=False)
class Feed:
    name: str
    dry: dict
    moisture: float
    bio_C: float
    verified: bool = True

    def __post_init__(self):
        tot = sum(self.dry.get(e, 0.0) for e in ELEMENTS)
        if abs(tot - 1.0) > 1e-6:
            raise ValueError(f"{self.name}: dry composition sums to {tot:.6f}, not 1")
        if not 0 <= self.moisture < 1 or not 0 <= self.bio_C <= 1:
            raise ValueError(f"{self.name}: moisture/bio_C out of range")

    def hhv_dry(self) -> float:
        d = {e: 100 * self.dry.get(e, 0.0) for e in ELEMENTS}
        return (
            0.3491 * d["C"] + 1.1783 * d["H"] + 0.1005 * d["S"] - 0.1034 * d["O"] - 0.0151 * d["N"] - 0.0211 * d["ash"]
        )

    def lhv_dry(self) -> float:
        water_per_kg = self.dry.get("H", 0.0) * (2 * AM["H"] + AM["O"]) / (2 * AM["H"])
        return self.hhv_dry() - H2O_VAP_25C * water_per_kg

    def lhv_ar(self) -> float:
        return self.lhv_dry() * (1 - self.moisture) - H2O_VAP_25C * self.moisture


def polymer_feed(polymer: str) -> Feed:
    rows = {r["polymer"]: r for r in params.load("polymers")}
    r = rows[polymer]
    n = {e: float(r[f"formula_{e}"]) for e in ("C", "H", "O", "Cl")}
    mw = sum(n[e] * AM[e] for e in n)
    dry = {e: n[e] * AM[e] / mw for e in n}
    dry.update(N=0.0, S=0.0, ash=0.0)
    params.note_use("polymers", r, "polymer")
    return Feed(polymer, dry, 0.0, float(r["biogenic_C_fraction"]), r["verified"])


ORGANIC_CL = (
    "food",
    "paper_cardboard",
    "yard_green",
    "wood",
    "textiles",
    "rubber_leather",
    "nappies",
    "textiles_14C",
    "rubber_leather_14C",
)


def _feed_base(name: str) -> float:
    return {r["name"]: float(r["value"]) for r in params.load("feed")}[name]


def component_feed(component: str) -> Feed:
    rows = {r["component"]: r for r in params.load("msw_components")}
    r = rows[component]
    raw = {e: float(r[e]) for e in ELEMENTS}
    if component in ORGANIC_CL:
        base_cl = _OV.get("msw.organic_Cl", _feed_base("msw.organic_Cl"))
        raw["Cl"] = _OV.get(f"{component.removesuffix('_14C')}.Cl", base_cl)
    tot = sum(raw.values())
    dry = {e: v / tot for e, v in raw.items()}
    params.note_use("msw_components", r, "component")
    moist = _OV.get(f"{component}.moisture_ar", float(r["moisture_ar"]))
    bio = _OV.get(f"{component}.bio_C", float(r["biogenic_C_fraction"]))
    return Feed(component, dry, moist / 100, bio, r["verified"])


def plastic_mix(region: str) -> Feed:
    rows = {r["region"]: r for r in params.load("plastic_mix")}
    r = rows[region]
    params.note_use("plastic_mix", r, "region")
    shares = {p: float(r[p]) for p in ("PE", "PP", "PS", "PET", "PVC")}
    tot = sum(shares.values())
    if abs(tot - 1) > 1e-3:
        raise ValueError("polymer shares must sum to 1")
    shares = {k: v / tot for k, v in shares.items()}
    ash = _OV.get("plastic.ash", float(r["ash_wt_pct_dry"])) / 100
    poly = blend_dry({polymer_feed(p): w for p, w in shares.items()}, name="polymers")
    dry = {e: poly.dry[e] * (1 - ash) for e in ELEMENTS}
    dry["ash"] += ash
    return Feed(
        f"plastics_{region}",
        dry,
        _OV.get("plastic.moisture_ar", float(r["moisture_ar"])) / 100,
        poly.bio_C,
        poly.verified and r["verified"],
    )


def blend_dry(parts: dict, name: str = "blend") -> Feed:
    W = sum(parts.values())
    dry = {e: sum(f.dry[e] * w for f, w in parts.items()) / W for e in ELEMENTS}
    C = dry["C"]
    bio = (sum(f.dry["C"] * f.bio_C * w for f, w in parts.items()) / W / C) if C > 0 else 1.0
    return Feed(name, dry, 0.0, bio, all(f.verified for f in parts))


def blend_as_received(parts: dict, name: str = "blend") -> Feed:
    W = sum(parts.values())
    dry_w = {f: w / W * (1 - f.moisture) for f, w in parts.items()}
    water = sum(w / W * f.moisture for f, w in parts.items())
    b = blend_dry(dry_w, name)
    return Feed(name, b.dry, water, b.bio_C, b.verified)


def msw(composition: dict, plastic_region: str = "us_residual_2018", name: str = "MSW") -> Feed:
    parts = {}
    for comp, w in composition.items():
        if w <= 0:
            continue
        f = plastic_mix(plastic_region) if comp == "plastic" else component_feed(comp)
        parts[f] = parts.get(f, 0.0) + w
    return blend_as_received(parts, name)


WAW_KEYS = (
    "food",
    "paper_cardboard",
    "yard_green",
    "wood",
    "textiles",
    "rubber_leather",
    "plastic",
    "glass",
    "metal",
    "misc_inorganic",
    "nappies",
    "other",
)
C14_SWAP = {"textiles": "textiles_14C", "rubber_leather": "rubber_leather_14C"}


C14_TARGET_FOSSIL = 0.40
C14_CALIBRATION_BASE = "us_combusted_2018"
_K14 = {}


def _raw_archetype(name):
    rows = {r["archetype"]: r for r in params.load("msw_archetypes")}
    r = rows[name]
    params.note_use("msw_archetypes", r, "archetype")
    c = {k: float(r[k]) for k in WAW_KEYS if k in r and r[k] not in (None, "")}
    for k in c:
        c[k] *= _OV.get(f"msw.{k}_factor", 1.0)
    return c


def c14_plastic_factor(target=None, region="us_residual_2018"):
    target = C14_TARGET_FOSSIL if target is None else target
    key = (target, region, _ovkey())
    if key not in _K14:
        base = {C14_SWAP.get(k, k): v for k, v in _raw_archetype(C14_CALIBRATION_BASE).items()}

        def fossil(k):
            c = dict(base)
            c["plastic"] *= k
            return 1 - msw(c, region).bio_C - target

        _K14[key] = brentq(fossil, 0.0, 1.5, xtol=1e-8)
    return _K14[key]


def archetype(name: str) -> dict:
    if name.endswith("_14C"):
        c = {C14_SWAP.get(k, k): v for k, v in _raw_archetype(name[:-4]).items()}
        c["plastic"] *= c14_plastic_factor()
        t = sum(c.values())
        return {k: 100 * v / t for k, v in c.items()}
    return _raw_archetype(name)


GHGRP_MSW_HHV = 9.95 * 1055.056 / 907.18474


def hv_matched_overrides(
    extra: dict | None = None, target: float = GHGRP_MSW_HHV, base: str = "us_combusted_2018"
) -> dict:
    extra = dict(extra or {})
    saved = dict(_OV)

    def gap(k):
        set_overrides(dict(extra, **{"msw.misc_inorganic_factor": k}))
        m = msw(archetype(base))
        return m.hhv_dry() * (1 - m.moisture) - target

    try:
        k = brentq(gap, 1.0, 200.0, xtol=1e-6)
    finally:
        set_overrides(saved)
    return dict(extra, **{"msw.misc_inorganic_factor": k})


def real_plastic_feed(name: str) -> Feed:
    rows = {r["name"]: r for r in params.load("real_plastic_feeds")}
    r = rows[name]
    params.note_use("real_plastic_feeds", r, "name")
    raw = {e: float(r[e]) for e in ELEMENTS}
    tot = sum(raw.values())
    return Feed(
        name,
        {e: v / tot for e, v in raw.items()},
        float(r["moisture_ar"]) / 100,
        float(r["biogenic_C_fraction"]),
        r["verified"],
    )


def added_plastic(kind: str) -> Feed:
    if kind in ("PE", "PP", "PS", "PET", "PVC"):
        return polymer_feed(kind)
    if kind.endswith("_MPW"):
        return real_plastic_feed(kind)
    return plastic_mix(kind)
