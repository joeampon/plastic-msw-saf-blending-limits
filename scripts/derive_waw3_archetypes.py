from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = "composition_msw_"
MAP = {
    "food": ["food_organic_waste"],
    "paper_cardboard": ["paper_cardboard"],
    "yard_green": ["yard_garden_green_waste"],
    "wood": ["wood"],
    "textiles": ["textile_waste"],
    "rubber_leather": ["rubber_leather"],
    "plastic": ["plastic"],
    "glass": ["glass"],
    "metal": ["metal", "weee"],
    "nappies": ["diapers_and_hygiene"],
    "other": ["other", "hazardous"],
}


def derive():
    d = pd.read_csv(ROOT / "data" / "raw" / "what_a_waste" / "waw3_country.csv")
    d = d.assign(group=d["income_id_2022"].replace({"UMC (2019)": "UMIC"}))
    d = d[d[P + "food_organic_waste_percent"].notna() & d[P + "plastic_percent"].notna() & d.group.notna()]
    comp = pd.DataFrame({k: sum(d[P + c + "_percent"].fillna(0) for c in cols) for k, cols in MAP.items()})
    comp = comp.div(comp.sum(axis=1), axis=0) * 100
    comp["group"] = d.group.values
    g = comp.groupby("group")
    out = g.mean().round(1)
    out["n"] = g.size()
    return out.loc[["HIC", "UMIC", "LMIC", "LIC"]]


if __name__ == "__main__":
    print(derive().to_string())
