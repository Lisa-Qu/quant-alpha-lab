# Architecture & Concepts

## Data flow (end-to-end)

```
                ┌─────────────────────────── Qlib (ML / quant core) ───────────────────────────┐
 cn_data  ──►  DataHandler (Alpha158 + custom factors)  ──►  DatasetH (train/valid/test split)
 (~/.qlib)         │ winsorize · fillna · z-score                     │
                   ▼                                                  ▼
              factor matrix                                  LGBModel (LightGBM)
                                                                      │  ŷ = predicted score
                                                                      ▼
                                          TopkDropoutStrategy ──► Backtest (cost+slippage)
                                                                      │
                                                                      ▼
                                   SigAnaRecord (IC/ICIR) · PortAnaRecord (ARR/IR/MDD/Sharpe)
                └──────────────────────────────────────────────────────────────────────────────┘

 RD-Agent (LLM multi-agent, Docker sandbox):
   hypothesis ─► Co-STEER writes factor code ─► Qlib backtest ─► feedback (bandit) ─► repeat
```

## Three experiments (the comparison)

| Experiment | Handler / source | Purpose |
|---|---|---|
| baseline   | Alpha158                  | reference metrics |
| custom     | Alpha158 + 3 original factors | does our alpha add OOS value? |
| rdagent    | RD-Agent mined factors    | can the agent beat hand-crafted? |

All evaluated **out-of-sample** (test = 2017–2020), same benchmark, same cost.

## Original factors (hypotheses)

| Factor | Expression | Economic rationale |
|---|---|---|
| OVN_REV | `-Mean($open/Ref($close,1)-1, 5)` | overnight gaps overreact, mean-revert |
| VP_DIV  | `-Corr($close/Ref($close,1), $volume/Ref($volume,1), 10)` | price moves unconfirmed by volume are weak |
| LOW_VOL | `-Std($close/Ref($close,1)-1, 20)` | low-volatility anomaly (leverage constraints) |

## Concept map (八股 → where it lives)

- **复权 (adjustment)**: Qlib applies `$factor` internally → returns comparable.
- **PIT / point-in-time**: Qlib calendar + handler avoid look-ahead.
- **train/valid/test 时序切分**: `segments` in YAML, never shuffled.
- **特征工程/正则化**: handler `Processor`s (RobustZScoreNorm/Fillna/CSRankNorm).
- **IC / RankIC / ICIR**: `SigAnaRecord` + `src/eval/analysis.py`.
- **过拟合 / OOS**: metrics reported only on the test segment.
- **组合优化**: `TopkDropoutStrategy` (simple); mean-variance is the extension.
- **回测成本**: `open_cost/close_cost/min_cost` in `port_analysis_config`.
- **AI agent 自动研发**: RD-Agent hypothesis→code→backtest→feedback loop.
