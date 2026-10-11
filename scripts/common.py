from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def require(*names):
    missing = [n for n in names if not (RES / n).exists()]
    if missing:
        raise SystemExit(
            "Missing in results/: "
            + ", ".join(missing)
            + "\nRun the earlier steps first (python reproduce.py runs them all in order)."
        )
