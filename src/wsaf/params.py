from __future__ import annotations
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "parameters"
_CACHE: dict[str, list[dict]] = {}
_used_unverified: set[str] = set()
_used_assumptions: set[str] = set()


def load(name: str) -> list[dict]:
    if name not in _CACHE:
        with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            v = str(r.get("verified", "")).strip().upper()
            r["status"] = v if v in ("TRUE", "DERIVED", "ASSUMPTION") else "FALSE"
            r["verified"] = v in ("TRUE", "DERIVED", "ASSUMPTION")
        _CACHE[name] = rows
    return [dict(r) for r in _CACHE[name]]


def note_use(name: str, row: dict, key: str) -> None:
    if not row["verified"]:
        _used_unverified.add(f"{name}:{row[key]}")
    elif row.get("status") in ("ASSUMPTION", "DERIVED"):
        _used_assumptions.add(f"{name}:{row[key]}:{row['status']}")


def assumptions_in_use() -> list[str]:
    return sorted(_used_assumptions)


def require_verified() -> None:
    if _used_unverified:
        raise RuntimeError(
            "Input check failed: parameters without a valid status were used: " + ", ".join(sorted(_used_unverified))
        )


def require_all_verified() -> None:
    bad = []
    for f in sorted(DATA.glob("*.csv")):
        rows = load(f.stem)
        if rows and "verified" in rows[0]:
            key = next(iter(rows[0]))
            bad += [f"{f.stem}:{r[key]}" for r in rows if r["status"] == "FALSE"]
    if bad:
        raise RuntimeError("Input check failed: parameter rows without a valid status: " + ", ".join(bad))
