#!/usr/bin/env bash
set -euo pipefail
if [[ -z "${XAUUSD_DATA_ROOT:-}" ]]; then
  echo "Set XAUUSD_DATA_ROOT to the already-existing CLEAN_V2 directory; no download is performed." >&2
  exit 2
fi
python -m unittest discover -s research-hub/motif_discovery -p 'test_*.py' -v
python research-hub/motif_discovery/discover_xauusd_motifs.py \
  --data-root "$XAUUSD_DATA_ROOT" \
  --output reports/xauusd-motif-discovery
