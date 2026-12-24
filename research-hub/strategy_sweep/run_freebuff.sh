#!/usr/bin/env bash
set -euo pipefail
: "\${XAUUSD_DATA_ROOT:?Set XAUUSD_DATA_ROOT to the existing XAUUSD_RESEARCH_CLEAN_V2 directory first}"
OUT="\${XAUUSD_SWEEP_OUTPUT:-reports/xauusd-method-sweep}"
python -m pytest -q research-hub/strategy_sweep/test_strategy_sweep.py
python research-hub/strategy_sweep/run_xauusd_method_sweep.py --data-root "$XAUUSD_DATA_ROOT" --output "$OUT"
python research-hub/strategy_sweep/summarize_results.py --input "$OUT"
