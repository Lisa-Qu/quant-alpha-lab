"""Read metrics from the latest Qlib (MLflow-backed) experiment runs and
produce a comparison table across experiments.

Qlib's SigAnaRecord logs IC / ICIR / Rank IC / Rank ICIR.
PortAnaRecord logs annualized return / information ratio / max drawdown
(under keys like '1day.excess_return_with_cost.*').

Usage:
    python src/run_workflow.py            # dump metrics of latest run
    python src/run_workflow.py --compare  # table across all experiments
"""
import argparse

import pandas as pd
import qlib
from qlib.workflow import R

# Metric keys we care about (substring match against logged metric names).
WANTED = [
    "IC", "ICIR", "Rank IC", "Rank ICIR",
    "annualized_return", "information_ratio", "max_drawdown",
]


def _latest_metrics(experiment_name: str) -> dict:
    """Return the metric dict of the most recent recorder in an experiment."""
    recorders = R.list_recorders(experiment_name=experiment_name)
    if not recorders:
        return {}
    # recorders is {id: Recorder}; pick the one with the newest start time.
    rec = max(recorders.values(), key=lambda r: r.start_time)
    metrics = rec.list_metrics()
    return {k: v for k, v in metrics.items()
            if any(w in k for w in WANTED)}


def _all_experiments() -> list:
    try:
        return [e.name for e in R.list_experiments().values()]
    except Exception:
        # fallback for older qlib: list_experiments returns names
        return list(R.list_experiments())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", action="store_true",
                    help="build a table across all experiments")
    args = ap.parse_args()

    # qlib.init() is required before using the workflow Recorder API.
    qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region="cn")

    if args.compare:
        rows = {}
        for exp in _all_experiments():
            m = _latest_metrics(exp)
            if m:
                rows[exp] = m
        if not rows:
            print("No metrics found. Run `make baseline` first.")
            return
        df = pd.DataFrame(rows).T
        pd.set_option("display.width", 200)
        print(df.to_string())
        df.to_csv("reports/comparison.csv")
        print("\nSaved -> reports/comparison.csv")
    else:
        # default qlib experiment name is 'workflow'
        m = _latest_metrics("workflow")
        for k, v in sorted(m.items()):
            print(f"{k:55s} {v}")


if __name__ == "__main__":
    main()
