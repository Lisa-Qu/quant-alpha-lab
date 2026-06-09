# quant-alpha-lab

End-to-end quantitative research pipeline on **Microsoft Qlib** + **RD-Agent**,
demonstrating ML-based alpha modeling, rigorous backtesting, and **LLM-agent
automated factor discovery** on A-share (CSI300) data.

> Portfolio project: hand-crafted alpha factors are benchmarked against
> Alpha158 and against factors auto-mined by an LLM multi-agent system.

## What it shows
- **ML modeling**: LightGBM over Alpha158 + 3 original factors.
- **Quant workflow**: adjusted prices, point-in-time splits, transaction-cost
  backtest, Top-K/Dropout portfolio.
- **Evaluation**: IC / RankIC / ICIR + annualized return / IR (information ratio) / max drawdown, all out-of-sample.
- **AI agent**: RD-Agent (hypothesis → code-gen → sandbox backtest → feedback) auto-discovers factors.

## Architecture
See [`docs/architecture.md`](docs/architecture.md) for the data-flow diagram and concept map.

**RD-Agent factor-mining cycle** — the agent acts as a quant researcher, iterating
hypothesis → code → backtest → feedback, with past results fed back as memory:

![RD-Agent factor-mining cycle](images/rdagent-cycle.png)

**Nested loops** — the outer R&D loop (RDLoop), the inner code-writing evolution
loop (CoSTEER, `max_loop=10`: write → multi-critic review → fix), and the 3-layer
LLM call stack (business → APIBackend cache/retry → LiteLLM → DeepSeek):

![RD-Agent nested loops and LLM call stack](images/rdagent-loop.png)

## Results (CSI300, OOS test 2017-01 — 2020-08, excess return **with cost**)

| Experiment | IC | RankIC | ICIR | RankICIR | Ann.Return | IR | MaxDD |
|---|---|---|---|---|---|---|---|
| baseline (Alpha158)          | 0.0505 | 0.0533 | 0.398 | 0.432 | 12.42% | 1.411 | -9.43% |
| + original factors (×3)      | 0.0523 | 0.0546 | 0.419 | 0.448 | 12.14% | 1.420 | -9.53% |
| RD-Agent mined (best single) | – | **0.0395** | – | – | – | – | – |

**Reading**: adding 3 hand-crafted factors to Alpha158 gives a small but
consistent **signal-quality** gain (IC/RankIC/ICIR and IR all up); raw return is
flat. Honest OOS result — no overclaiming. Single-factor diagnostics in
[`reports/single_factor_ic.csv`](reports/single_factor_ic.csv): `VP_DIV` is the
strongest standalone (RankIC 0.025, ICIR 0.18); `OVN_REV` did not hold OOS.
> **Phase 3**: RD-Agent autonomously mined momentum/reversal/volatility/VWAP factors over 10 loops (best single-factor Rank IC **0.0395**), running fully docker-free in conda mode — see [reports/phase3_rdagent_factors.md](reports/phase3_rdagent_factors.md) and [docs/phase3_rdagent.md](docs/phase3_rdagent.md).

## Quickstart
```bash
# 0. setup (creates conda env `quant`, installs deps)
brew install libomp            # macOS: LightGBM OpenMP dependency
make setup
make data                      # download CSI300 cn_data into ~/.qlib

# 1. baseline
make baseline

# 2. original factors
PYTHONPATH=. python src/eval/analysis.py        # single-factor IC test
PYTHONPATH=. make factor                        # full workflow w/ custom factors

# 3. RD-Agent (needs Docker + rdagent/.env) — see rdagent/README.md
make rdagent
make ui

# eval: comparison table
make eval
```

> **Network note**: this dev machine has a macOS system proxy that 403s
> off-campus; the `Makefile` clears proxy vars for all network targets.

## Layout
```
configs/   Qlib YAML workflows (baseline, custom-factor)
src/       factors, custom handler, evaluation, recorder reader
rdagent/   RD-Agent config + run guide
docs/      architecture + concept map
reports/   exported metrics & comparison tables
```

## Tech capabilities covered
ML/DL modeling · feature engineering · backtesting · IC/ICIR evaluation ·
OOS discipline · multi-agent LLM R&D · code-gen + sandbox execution ·
reproducible env (conda/Makefile).
