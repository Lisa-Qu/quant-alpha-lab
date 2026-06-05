# quant-alpha-lab — reproducible pipeline
# NOTE: this machine has a macOS system proxy (Duke) that 403s off-campus.
# Network targets clear proxy vars via $(NOPROXY).

CONDA_ENV := quant
PY := $(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/python
NOPROXY := env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy no_proxy='*' NO_PROXY='*'

.PHONY: setup data baseline factor rdagent eval ui health clean

setup:            ## create env + install deps (run once)
	$(NOPROXY) conda create -n $(CONDA_ENV) python=3.11 -y || true
	$(NOPROXY) $(PY) -m pip install pyqlib rdagent

data:             ## download A-share cn_data into ~/.qlib
	$(NOPROXY) bash data/download_cn_data.sh

baseline:         ## Phase 1: run Qlib LightGBM/Alpha158 benchmark
	$(NOPROXY) $(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/qrun configs/baseline_lgb_alpha158.yaml baseline

factor:           ## Phase 2: run custom-factor workflow (PYTHONPATH for custom handler)
	PYTHONPATH=. $(NOPROXY) $(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/qrun configs/custom_factor_lgb.yaml custom

eval:             ## export metrics & comparison table from latest runs
	$(PY) src/run_workflow.py --compare

rdagent:          ## Phase 3: RD-Agent factor mining (needs Docker + rdagent/.env)
	cd rdagent && $(NOPROXY) $(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/rdagent fin_factor

ui:               ## RD-Agent monitoring UI
	$(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/rdagent ui --port 19899 --log-dir rdagent/log

health:           ## environment health checks
	$(PY) -c "import qlib; print('qlib', qlib.__version__)"
	$(NOPROXY) $(HOME)/miniconda3/envs/$(CONDA_ENV)/bin/rdagent health_check || echo "rdagent health_check needs Docker"

clean:
	rm -rf mlruns/ log/ rdagent/log/
