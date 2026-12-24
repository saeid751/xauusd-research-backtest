# XAUUSD recurring-motif discovery

This is an additional research stage. It does not replace the existing F01–F50 method sweep and it does not download data.

## Run in Freebuff

Use only the already-existing, locally available \`XAUUSD_RESEARCH_CLEAN_V2\` directory. Do not fetch or redownload the storage branch as part of this script.

\`\`\`bash
export XAUUSD_DATA_ROOT="/absolute/path/to/XAUUSD_RESEARCH_CLEAN_V2"
bash research-hub/motif_discovery/run_freebuff.sh
\`\`\`

PowerShell:

\`\`\`powershell
$env:XAUUSD_DATA_ROOT = "D:\data\XAUUSD_RESEARCH_CLEAN_V2"
python -m unittest discover -s research-hub/motif_discovery -p "test_*.py" -v
python research-hub/motif_discovery/discover_xauusd_motifs.py --data-root "$env:XAUUSD_DATA_ROOT" --output reports/xauusd-motif-discovery
\`\`\`

The loader refuses any dataset other than the pinned CLEAN_V2 manifest/fingerprint, checks all 284 Parquet SHA-256 values, month status, row counts, timestamp uniqueness/order, OHLC geometry and exact BID/ASK timestamp pairing. It never repairs, fills, downloads, overwrites, or moves source data.

## What it does

- Treats each timeframe as an ordered candle sequence, not independent rows.
- Scans M1, M5 and M15 with windows of 8, 16 and 32 candles.
- Encodes a scale-normalized close path plus candle body, upper/lower wick and close-location morphology using PAA and quantized signatures.
- Learns motif signatures only in Development (2016–2022), requires at least four non-overlapping training occurrences, and then searches exact signatures in Validation (2023–2024) and Lockbox (2025–2026).
- Splits motif sequences at every missing timeframe bar; it never bridges missing minutes, weekends or session gaps with synthetic candles.
- Writes each marked occurrence and its surrounding five pre-pattern and twenty post-pattern candles to \`motif_candles.csv\`.
- Measures forward long/short Bid/Ask P&L after the next M1 bar for 3/5/10/20 timeframe-bar horizons.

## Outputs

- \`motif_catalog.csv\`: pattern IDs, timeframe, window length, training occurrence count and signature.
- \`motif_occurrences_event_study.csv\`: every marked occurrence and its forward event outcomes.
- \`motif_candles.csv\`: OHLC morphology for pre-pattern, pattern and post-pattern candles.
- \`motif_metrics.csv\`: Dev/Val/Lockbox event-study metrics by pattern, side and horizon.
- \`report.json\`: run summary and exploratory Validation candidates.

## Important interpretation limit

This is a motif detector and forward event study, not a finished trading-system backtest. The current version does not simulate SL/TP, position overlap, daily loss limits, commissions, slippage beyond the observed Bid/Ask spread, clustered confidence intervals, multiple-testing correction, nested walk-forward or Lockbox promotion. The simple 95% intervals are descriptive and ignore dependence between events. A positive Validation candidate must be converted into a pre-registered executable setup and tested with the project's full causal Bid/Ask simulator before it can be called profitable. Lockbox must not be used to select patterns or parameters.
