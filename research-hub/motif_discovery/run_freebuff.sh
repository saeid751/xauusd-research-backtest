#!/usr/bin/env bash
set -euo pipefail
: "\${XAUUSD_DATA_ROOT:?Set XAUUSD_DATA_ROOT to the already-existing CLEAN_V2 directory; no download is performed.}"
python -m unittest discover -s research-hub/motif_discovery -p 'test_*.py' -v
python research-hub/motif_discovery/discover_xauusd_motifs.py \
  --data-root "$XAUUSD_DATA_ROOT" \
  --output reports/xauusd-motif-discovery
