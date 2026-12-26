# LiteFinance MT5 XAUUSD_l — Separate Data Archive

This directory is reserved exclusively for raw/exported data from the LiteFinance MT5 symbol `XAUUSD_l`.

## Source separation

- **Source:** LiteFinance MT5 (not Dukascopy).
- **Symbol:** `XAUUSD_l` — Gold vs US Dollar.
- **Purpose:** independent source validation and backtesting.
- **Do not mix** these files with the Dukascopy BID/ASK archive under the `storage/` branch.
- Preserve original exports unchanged. Any normalized/derived data must go into a separate subdirectory and include reproducible build metadata.

## Intended layout

```text
data/litefinance_mt5/
  README.md
  raw/
    M1/
    M5/
    M15/
    M30/
    H1/
    H4/
    D1/
    W1/
    MN1/
  manifests/
    files.csv
    sha256sums.txt
    coverage.json
  reports/
    extraction_report.md
    validation_report.md
```

Only timeframes actually exported from MT5 should be included. Do not synthesize missing bars or silently fill gaps. Record timezone, timestamp convention, OHLCV/tick-volume/spread fields, export range, symbol properties, and extraction time.

## Current status (2026-12-26)

**Transfer pending — no LiteFinance binary data has been uploaded by this commit.**

The prior Freebuff audit report (2026-12-25) described 188 monthly M1 CSV files for 2011-05 through 2026-12 (5,517,635 rows), with 2012-03 severely incomplete and 33 unexplained gaps over one hour. That audit is M1-only; it does not prove that all higher timeframes have been exported or validated.

The prior audit also identified a LiteFinance server-history limitation for M1 around 2012-03. Do not overwrite or replace the existing source data on that basis.

## Acceptance checks before backtesting

1. Inventory every source file and timeframe; preserve original names.
2. Verify file count, byte size, date range, row count, timestamp ordering, duplicate timestamps, and OHLC invariants.
3. Compute SHA-256 for every file and a top-level manifest.
4. Validate coverage and gaps per timeframe; classify sessions/holidays separately from unexplained gaps.
5. Confirm whether each timeframe is broker-native or derived from a lower timeframe.
6. Read the uploaded files back from the repository and independently verify hashes before marking the dataset usable.

No data is considered backtest-ready merely because it was uploaded.
