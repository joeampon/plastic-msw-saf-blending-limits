import csv, json, sys, urllib.error, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = "https://data.epa.gov/efservice/C_BIOGENIC_CO2_DETAILS/ROWS/{a}:{b}/JSON"
IDS_FILE = ROOT / "data" / "validation" / "epa_ghgrp_wte_biogenic_fraction.csv"


def facility_ids():
    with open(IDS_FILE, newline="", encoding="utf-8") as fh:
        rows = {r["statistic"]: r["value"] for r in csv.DictReader(fh)}
    return {int(i) for i in rows["facility_ids"].split()}


def fetch():
    rows, a, step = [], 0, 10000
    while True:
        try:
            with urllib.request.urlopen(URL.format(a=a, b=a + step - 1), timeout=120) as r:
                chunk = json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            raise SystemExit(
                f"Could not reach data.epa.gov ({e}). This optional script needs internet access; "
                "data/validation/epa_ghgrp_wte_biogenic_fraction.csv already holds the summary."
            ) from None
        rows += chunk
        if len(chunk) < step:
            return rows
        a += step


def main():
    df = pd.DataFrame(fetch())
    df = df[df.msw_sample_analysis_result.notna() & (df.msw_sample_analysis_result != "")].copy()
    df["v"] = pd.to_numeric(df.msw_sample_analysis_result, errors="coerce")
    df.loc[df.v > 1, "v"] /= 100
    df = df[
        df.facility_id.isin(facility_ids()) & df.v.between(0.05, 0.99, inclusive="neither") & ~np.isclose(df.v, 0.25)
    ]
    (ROOT / "results").mkdir(exist_ok=True)
    df[["facility_id", "facility_name", "reporting_year", "unit_name", "v"]].to_csv(
        ROOT / "results" / "ghgrp_14c_wte_samples.csv", index=False, lineterminator="\n"
    )
    v = df.v.values
    ex = np.isclose(v, 0.60)
    per = df.groupby("facility_id").v
    out = {
        "n_samples": len(v),
        "n_plants": df.facility_id.nunique(),
        "median": np.median(v),
        "IQR": np.percentile(v, [25, 75]).tolist(),
        "P5_P95": np.percentile(v, [5, 95]).tolist(),
        "share_exactly_0.60": ex.mean(),
        "median_without_0.60": np.median(v[~ex]),
        "IQR_without_0.60": np.percentile(v[~ex], [25, 75]).tolist(),
        "plant_median_of_medians": per.median().median(),
        "plant_median_without_0.60": df[~np.isclose(df.v, 0.60)].groupby("facility_id").v.median().median(),
        "plant_medians_IQR": per.median().quantile([0.25, 0.75]).tolist(),
        "plant_medians_min_max": [per.median().min(), per.median().max()],
        "plant_mean_of_means": per.mean().mean(),
        "plant_year_median_of_medians": df.groupby(["facility_id", "reporting_year"]).v.median().median(),
        "share_samples_ge_0.594": float((v >= 0.594).mean()),
        "share_plants_median_ge_0.594": float((per.median() >= 0.594).mean()),
        "median_by_year": df.groupby("reporting_year").v.median().round(3).to_dict(),
    }
    rng = np.random.default_rng(1)
    meds = per.median().values
    boot = [np.median(rng.choice(meds, len(meds))) for _ in range(2000)]
    out["bootstrap_95ci_plant_median"] = np.percentile(boot, [2.5, 97.5]).tolist()
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    sys.exit(main())
