# RD-Agent — automated factor mining (Phase 3)

RD-Agent runs an LLM multi-agent loop (hypothesis → code generation via
Co-STEER → Qlib backtest → feedback) to discover factors/models automatically.

## Prerequisites
1. **Docker** (Docker Desktop on macOS) — RD-Agent runs backtests in a container.
   Verify: `docker run hello-world`.
2. **LLM key** — copy `../.env.example` to `./.env` and fill DeepSeek credentials.
3. Env `quant` with `rdagent` installed.

## Run
```bash
# from repo root
cp .env.example rdagent/.env      # then edit rdagent/.env
make health                       # checks qlib + rdagent + docker
make rdagent                      # = rdagent fin_factor   (factor mining)
make ui                           # monitoring UI at http://127.0.0.1:19899
```

Other scenarios:
- `rdagent fin_model`  — model evolution
- `rdagent fin_quant`  — joint factor+model optimization

## Cost / time control
Each task caps Implementation at 600s and Validation at 3600s and consumes
DeepSeek tokens. Start with a short run; inspect the trajectory in the UI before
scaling up.

## Output to collect for the writeup
- mined factor expressions + their IC/ICIR
- a UI screenshot of one hypothesis→code→backtest→feedback trajectory
- one failure case (code error / loop / weak factor) for the attribution section
