import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def steps(args):
    run_all = ["scripts/run_all.py", "--mc", str(args.mc), "--sobol", str(args.sobol)]
    if args.jobs:
        run_all += ["--jobs", str(args.jobs)]
    return [
        ["-m", "unittest", "discover", "-s", "tests"],
        ["scripts/calibrate_organic_cl.py"],
        ["scripts/validate.py"],
        run_all,
        ["scripts/hv_check.py"],
        ["scripts/collect_numbers.py"],
        ["scripts/rec_indicative.py"],
        ["scripts/check_equations.py"],
        ["scripts/revision_analyses.py"] + (["--jobs", str(args.jobs)] if args.jobs else []),
        ["scripts/worked_example.py"],
        ["scripts/process_streams.py"],
        ["scripts/make_figures.py"],
        ["scripts/make_tables.py"],
        ["scripts/si/build_si.py", "--md-only"],
    ]


def main():
    ap = argparse.ArgumentParser(description="Run every step of the analysis in order.")
    ap.add_argument("--mc", type=int, default=2000, help="Monte Carlo draws, at least 2 (article: 2000)")
    ap.add_argument("--sobol", type=int, default=1024, help="Saltelli base sample size, a power of 2 (article: 1024)")
    ap.add_argument("--jobs", type=int, default=0, help="worker processes (default: all cores)")
    args = ap.parse_args()
    if args.mc < 2:
        ap.error("--mc must be at least 2")
    if args.sobol < 2 or args.sobol & (args.sobol - 1):
        ap.error("--sobol must be a power of 2 (for example 64 or 1024)")
    if (args.mc, args.sobol) != (2000, 1024):
        print(
            "Note: this run overwrites results/ and figures/ with an analysis of a different size from the article's.",
            flush=True,
        )
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "figures").mkdir(exist_ok=True)
    t0 = time.time()
    for cmd in steps(args):
        print(f"\n=== python {' '.join(cmd)}", flush=True)
        if subprocess.run([sys.executable, *cmd], cwd=ROOT).returncode != 0:
            sys.exit(f"Step failed: python {' '.join(cmd)}")
    print(f"\nAll steps finished in {(time.time() - t0) / 60:.0f} min", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
