import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wsaf import plant, lca, tea, gasifier as gz, synthesis as sy

US, MIX = "us_residual_2018", "us_residual_2018"
MW = {
    "H2": 2.016,
    "CO": 28.010,
    "CO2": 44.009,
    "H2O": 18.015,
    "CH4": 16.043,
    "N2": 28.014,
    "NH3": 17.031,
    "H2S": 34.08,
    "HCl": 36.46,
    "C10H8": 128.17,
}
p, lp, tp = plant.load_process_params(), lca.load_lca_params(), tea.load_tea_params()
D = tp["plant_dry_tpd"] / 24.0


def streams(x):
    r = plant.run_case(US, MIX, x, True, p)
    g, feed = r["syngas"], r["feed"]
    gr = gz.run(feed, p)
    sr = sy.run(g, p)
    w_tgt = p["moisture_after_dryer"] / (1 - p["moisture_after_dryer"])
    w_feed = feed.moisture / (1 - feed.moisture)
    water_kept = min(w_feed, w_tgt)
    d = r["wgs_shift_mol"]
    clean = {
        "H2": g["H2"] + d,
        "CO": g["CO"] - d,
        "CO2": (g["CO2"] + d) * (1 - p["agr_CO2_removal"]),
        "CH4": g["CH4"],
        "N2": g["N2"],
    }
    clean_kg = sum(n * MW[k] for k, n in clean.items()) / 1000
    raw_dry_kg = sum(n * MW[k] for k, n in g.items() if k != "H2O") / 1000
    c = r["carbon"]
    co2 = lambda mol: mol * 44.009 / 1000
    e = r["energy"]
    fuels = r["fuels_kg"]
    mj = r["fuels_MJ"]
    ci = {cf: lca.carbon_intensity(r, lp, cf) for cf in ("none", "landfill", "us_mix")}
    t = lambda kg_per_kg_dry: kg_per_kg_dry * D
    mw = lambda mj_per_kg_dry: mj_per_kg_dry * D * 1000 / 3600
    out = {
        "x": x,
        "raw_msw": t(r["msw_raw_per_kg_dry"]),
        "recovered_metal_glass": t(sum(r["recovered"].values())),
        "residual_msw": t(r["msw_ar_per_kg_dry"]),
        "plastic": t(r["plastic_ar_per_kg_dry"]),
        "blend_ar": t(r["kg_ar_per_kg_dry"]),
        "dryer_water": t(max(0.0, w_feed - water_kept)),
        "dried_feed": t(1 + water_kept),
        "dry_feed": D,
        "oxygen": t(r["energy"]["O2_kg"]),
        "oxidant": t(r["energy"]["O2_kg"] + gr.N2_from_O2 * MW["N2"] / 1000),
        "char": t(gr.char_C * 12.011 / 1000),
        "char_ash": t(gr.char_C * 12.011 / 1000 + feed.dry["ash"]),
        "shift_condensate": t((sr["wgs_steam_mol"] - sr["wgs_shift_mol"]) * MW["H2O"] / 1000),
        "ft_water": t(sr["ft_water_mol"] * MW["H2O"] / 1000),
        "h2s": t(sr["H2S_removed"] * 34.08 / 1000),
        "tar": t(g.get("C10H8", 0.0) * 128.17 / 1000),
        "condensate": t((g["H2O"] * MW["H2O"]) / 1000),
        "shift_steam": t(sr["wgs_steam_mol"] * MW["H2O"] / 1000),
        "steam": t(r["gasifier_steam_kg"]),
        "raw_syngas": t(r["raw_syngas_kg"]),
        "raw_syngas_dry": t(raw_dry_kg),
        "H2_CO_raw": r["H2_CO_raw"],
        "ash": t(feed.dry["ash"]),
        "HCl_NH3": t((g["HCl"] * MW["HCl"] + g["NH3"] * MW["NH3"]) / 1000),
        "gasifier_balance_t_h": t(
            1
            + min(w_feed, w_tgt)
            + r["energy"]["O2_kg"]
            + gr.N2_from_O2 * MW["N2"] / 1000
            + r["gasifier_steam_kg"]
            - r["raw_syngas_kg"]
            - feed.dry["ash"]
            - gr.char_C * 12.011 / 1000
        ),
        "co2_agr": t(r["co2_agr_kg"]),
        "co2_agr_bio_share": c["biogenic"]["agr"] / c["agr"],
        "clean_syngas": t(clean_kg),
        "H2_CO_clean": clean["H2"] / clean["CO"],
        # FT tail gas and refinery light ends burned in B-301, by mass balance over FT and the refinery
        # (clean syngas in; liquid fuels and FT reaction water out; refinery hydrogen comes from the same gas)
        "fuel_gas": t(clean_kg - sum(fuels.values()) - sr["ft_water_mol"] * MW["H2O"] / 1000),
        "jet": t(fuels["jet"]),
        "naphtha": t(fuels["naphtha"]),
        "diesel": t(fuels["diesel"]),
        "jet_MW": mw(mj["jet"]),
        "naphtha_MW": mw(mj["naphtha"]),
        "h2_import": t(r["H2_import_kg"]),
        "flue_co2": t(co2(c["flue"])),
        "flue_co2_bio_share": c["biogenic"]["flue"] / c["flue"],
        "gross_power_MW": mw(e["gross_power"]),
        "demand_MW": mw(e["demand"] + e["lp_penalty"]),
        "net_power_MW": mw(e["net_power"]),
        "feed_MW": mw(feed.lhv_dry()),
        "carbon_share": {"fuels": c["fuels"] / c["feed"], "agr": c["agr"] / c["feed"], "flue": c["flue"] / c["feed"]},
        "fossil_C_share_feed": 1 - feed.bio_C,
        "CI": {cf: v["CI"] for cf, v in ci.items()},
        "CI_breakdown_landfill": ci["landfill"]["breakdown_g_per_MJ"],
    }
    return out


res = {
    "basis": {
        "plant_dry_t_per_h": D,
        "archetype": US,
        "plastic": MIX,
        "capture": True,
        "note": "t/h unless MW; carbon shares of feed carbon; CI in g CO2e/MJ jet",
    },
    "cases": [streams(x) for x in (0.0, 0.2, 0.4)],
}
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "process_streams.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
print(f"{'stream (t/h unless MW)':24s}" + "".join(f"{'x = ' + format(c['x'], '.1f'):>11s}" for c in res["cases"]))
for k in res["cases"][0]:
    if k not in ("x", "carbon_share", "CI", "CI_breakdown_landfill"):
        print(f"{k:24s}" + "".join(f"{c[k]:11.3f}" for c in res["cases"]))
print("written to results/process_streams.json")
