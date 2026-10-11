from __future__ import annotations

TARGETS = {
    "CORSIA 10%": (0.10, "baseline_corsia"),
    "50%": (0.50, "baseline_corsia"),
    "EU 65%": (0.65, "baseline_eu"),
    "EU 70%": (0.70, "baseline_eu"),
}
REDUCTION_LABEL = {
    "CORSIA 10%": "10 % below 89",
    "50%": "50 % below 89",
    "EU 65%": "65 % below 94",
    "EU 70%": "70 % below 94",
}


def threshold(name, lp):
    red, base = TARGETS[name]
    return (1 - red) * lp[base]
