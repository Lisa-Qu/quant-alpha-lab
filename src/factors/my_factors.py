"""Original alpha factors — each has an explicit economic rationale.

Factors are expressed in Qlib's expression language and consumed by
src/handlers/custom_handler.py. Keeping them here (separate from the handler)
makes the hypotheses auditable and easy to extend.

Qlib operators used:
    $open/$close/$volume : adjusted (forward-adjusted) price/volume fields;
                           raw traded price would be $close/$factor.
    Ref(x, n)            : value n bars ago
    Mean / Std / Corr    : rolling window stats
"""

# name -> (qlib_expression, hypothesis)
CUSTOM_FACTORS = {
    # H1: Overnight gaps overreact to news and partially mean-revert.
    #     Negative mean of recent overnight returns => buy what gapped down.
    #     NOTE: Qlib expressions lack unary minus (__neg__); use `0 - (...)`.
    "OVN_REV": (
        "0 - Mean($open/Ref($close, 1) - 1, 5)",
        "Overnight-return reversal: 5d mean of (open/prev_close-1), negated.",
    ),
    # H2: Price moves not confirmed by volume are weak and revert.
    #     Negative price-volume change correlation flags unconfirmed trends.
    "VP_DIV": (
        "0 - Corr($close/Ref($close, 1), $volume/Ref($volume, 1), 10)",
        "Volume-price divergence: 10d corr of price-change vs volume-change, negated.",
    ),
    # H3: Low-volatility anomaly — low realized vol stocks earn higher
    #     risk-adjusted returns (leverage-constraint explanation).
    "LOW_VOL": (
        "0 - Std($close/Ref($close, 1) - 1, 20)",
        "Low idiosyncratic volatility: 20d std of daily returns, negated.",
    ),
}


def fields_and_names():
    """Return (expressions, names) for injection into a Qlib handler."""
    names = list(CUSTOM_FACTORS.keys())
    fields = [CUSTOM_FACTORS[n][0] for n in names]
    return fields, names
