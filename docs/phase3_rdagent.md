# Phase 3: RD-Agent Automated Factor Mining (Docker-free, conda mode)

RD-Agent runs an LLM multi-agent loop — hypothesis -> code generation (Co-STEER)
-> local execution -> multi-critic evaluation -> feedback -> repeat — to discover
alpha factors autonomously. Here it runs **without Docker** (no sudo / Docker Hub
blocked on the server) using RD-Agent conda mode.

## Setup that makes it Docker-free
1. `rdagent/.env`: DeepSeek chat + SiliconFlow bge-m3 embedding, plus
   `MODEL_CoSTEER_ENV_TYPE=conda` (uses QlibCondaEnv; auto-creates env rdagent4qlib).
2. Pre-generate the factor data so RD-Agent skips its hardcoded-Docker data step
   (generate_data_folder_from_qlib). Put daily_pv.h5 in:
   - rdagent/git_ignore_folder/factor_implementation_source_data/daily_pv.h5  (full)
   - rdagent/git_ignore_folder/factor_implementation_source_data_debug/daily_pv.h5 (100 insts, 2018-19)

## Run
    cd ~/quant-alpha-lab/rdagent
    conda run -n quant rdagent fin_factor      # mining loop
    conda run -n quant rdagent ui --port 19899 --log-dir log   # trajectory UI

## What the trajectory shows (real run)
The agent proposed Momentum/Volatility factors, wrote pandas code, executed it
locally, and its critics flagged exactly the quant pitfalls that matter:
adjusted vs raw close (复权), look-ahead bias (未来函数), NaN handling — iterating
until a correct implementation, then training a model + backtest in rdagent4qlib.
