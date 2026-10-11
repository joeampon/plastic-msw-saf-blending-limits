from __future__ import annotations
import csv
from pathlib import Path
from . import params

ROOT = Path(__file__).resolve().parents[2]
REGIME = {0: "none", 1: "minimal", 2: "moderate", 3: "active"}
_LFGCE = None


def doc_table() -> dict:
    out = {}
    for r in params.load("landfill_doc"):
        params.note_use("landfill_doc", r, "component")
        out[r["component"]] = (float(r["DOC_dry"]), float(r["DOCf"]), r["lfg_category"])
    return out


def lfgce(category: str, climate: str, collection: str) -> float:
    global _LFGCE
    if collection == "none":
        return 0.0
    if _LFGCE is None:
        t = {}
        with open(
            ROOT / "data" / "raw" / "policy" / "corsia_doc07_landfill_tables.csv", newline="", encoding="utf-8"
        ) as f:
            rows = [l for l in f if not l.startswith("#")]
        for r in csv.DictReader(rows):
            if r["table"] == "T4_LFGCE":
                t[(r["item"], r["climate"], r["collection"])] = float(r["value"])
        _LFGCE = t
    return _LFGCE[(category, climate, collection)]


def regime(lp: dict) -> tuple[str, str]:
    climate = "temperate_wet" if lp.get("lf_climate_wet", 1) >= 0.5 else "temperate_dry"
    return climate, REGIME[int(round(lp.get("lf_collection", 2)))]
