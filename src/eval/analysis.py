"""Single-factor diagnostics for the original factors.

For each custom factor: compute the daily cross-sectional Rank IC series vs
next-day return, then summarize IC mean / ICIR, and a long-short quantile spread.

Usage (from repo root):
    PYTHONPATH=. python src/eval/analysis.py
"""
import numpy as np
import pandas as pd

import qlib
from qlib.data import D

from src.factors.my_factors import CUSTOM_FACTORS

MARKET = "csi300"
START, END = "2017-01-01", "2020-08-01"   # OOS window (matches test segment)
LABEL = "Ref($close, -1)/$close - 1"       # next-day return


def rank_ic_series(factor: pd.Series, label: pd.Series) -> pd.Series:
    """Daily cross-sectional Spearman corr between factor and forward return."""
    df = pd.DataFrame({"f": factor, "y": label}).dropna()
    # index levels: (datetime, instrument)
    return df.groupby(level="datetime").apply(
        lambda g: g["f"].corr(g["y"], method="spearman") if len(g) > 5 else np.nan
    ).dropna()


def quantile_spread(factor: pd.Series, label: pd.Series, q: int = 5) -> float:
    """Mean forward return of top quintile minus bottom quintile."""
    df = pd.DataFrame({"f": factor, "y": label}).dropna()

    def _spread(g):
        if len(g) < q * 2:
            return np.nan
        ranks = g["f"].rank(pct=True)
        top = g.loc[ranks >= 1 - 1 / q, "y"].mean()
        bot = g.loc[ranks <= 1 / q, "y"].mean()
        return top - bot

    return df.groupby(level="datetime").apply(_spread).dropna().mean()


def main():
    qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region="cn")
    instruments = D.instruments(MARKET)

    rows = {}
    for name, (expr, _) in CUSTOM_FACTORS.items():
        data = D.features(instruments, [expr, LABEL],
                          start_time=START, end_time=END)
        data.columns = ["f", "y"]
        ic = rank_ic_series(data["f"], data["y"])
        rows[name] = {
            "RankIC_mean": ic.mean(),
            "RankIC_std": ic.std(),
            "ICIR": ic.mean() / ic.std() if ic.std() else np.nan,
            "IC>0_ratio": (ic > 0).mean(),
            "LS_spread(daily)": quantile_spread(data["f"], data["y"]),
        }

    out = pd.DataFrame(rows).T
    pd.set_option("display.width", 200)
    print(out.to_string())
    out.to_csv("reports/single_factor_ic.csv")
    print("\nSaved -> reports/single_factor_ic.csv")


if __name__ == "__main__":
    main()
