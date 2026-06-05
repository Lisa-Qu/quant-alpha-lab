# Phase 3 Results — RD-Agent Autonomous Factor Mining

Run: rdagent fin_factor, conda mode (no Docker), DeepSeek chat + SiliconFlow
bge-m3 embedding, A-share CSI300. 10 R&D loops (Loop 0-9).

## Factors the agent discovered autonomously
Each came with a LaTeX formulation, economic rationale, generated pandas code,
local execution, and multi-critic review (critics repeatedly flagged
adjusted-vs-raw close and look-ahead bias - the core quant pitfalls).

| Factor (agent-generated) | Formulation | Rationale |
|---|---|---|
| Momentum 5d  | P_{t-1}/P_{t-6} - 1    | underreaction to recent info |
| Momentum 10d | P_{t-1}/P_{t-11} - 1   | medium-term trend |
| Reversal 5d  | -(P_{t-1}/P_{t-6} - 1) | short-term mean reversion |
| Reversal 10d | -(P_{t-1}/P_{t-11} - 1)| medium-term reversal |
| Volatility 5d/10d | std of daily returns over window | risk / vol clustering |
| VWAP trend   | close vs 5d volume-weighted avg price | volume-confirmed move |

Best single-factor backtest Rank IC ~ 0.0395 (IC ~ 0.027). No factor beat the
Alpha158 SOTA bar over 10 loops (expected - single factors are weak).

## Why this matters
The agent independently re-derived the SAME factor families hand-designed in
Phase 2 (momentum / volatility / volume-price), with comparable or higher
single-factor IC - fully automatically. That is the JD-relevant capability:
an LLM multi-agent system running the alpha-research loop end to end.
