# XAUUSD Raw M1 Archive Audit — Runbook

## Purpose

Use `scripts/audit_raw_m1_archive.py` to audit every existing Dukascopy raw M1 CSV in both `data/raw/dukascopy/bid/` and `data/raw/dukascopy/ask/` in one reproducible run. This replaces fragmented manual checks for file counts, row counts, duplicates, timestamp alignment, Bid/Ask synchronization, OHLC validity, and gaps.

## Safety

- The script does not download, rename, delete, edit, or rewrite any raw CSV.
- It reads all matching CSVs in both side directories and computes SHA-256 for each input file.
- It writes only two generated reports by default:
  - `reports/data_quality/full_archive_audit.json`
  - `reports/data_quality/full_archive_audit.md`
- It does not run a strategy backtest, create candles, or start a workflow.
- It requires the existing Python dependencies `pandas` and `numpy`.

## Run once from the repository/workspace root

```bash
python scripts/audit_raw_m1_archive.py
```

Optional: retain a monthly table for a particular year while keeping the global Bid/Ask totals and Anti-Join across the entire archive:

```bash
python scripts/audit_raw_m1_archive.py --year 2026
```

If the script is launched from a different directory, specify the workspace root:

```bash
python scripts/audit_raw_m1_archive.py --root /absolute/path/to/xauusd-research-backtest
```

## What it checks

1. Discovers all CSV files under both Bid and Ask directories and records file path, byte size, SHA-256, row count, and last five physical rows.
2. Checks required columns (`timestamp`, `open`, `high`, `low`, `close`) and records unreadable or malformed files.
3. Parses numeric timestamps as Unix epoch milliseconds and normalizes timestamps to UTC. ISO timestamps with offsets are normalized to UTC; naive datetime text is assumed UTC and counted explicitly.
4. Counts invalid timestamps, out-of-order rows, timestamps not aligned to a minute boundary, duplicates within files and across files.
5. Detects duplicate timestamp groups whose OHLC values conflict. No duplicate is silently erased from the evidence.
6. Checks missing/non-finite OHLC, non-positive prices, invalid High/Low relationships, and records the counts per file and per side.
7. Computes the unique-timestamp sets for Bid and Ask across the entire archive, then reports the full Bid-only and Ask-only Anti-Join records with timestamp, OHLC, source file, and source row number.
8. Produces monthly Bid/Ask raw-valid-row counts, unique timestamp counts, duplicate counts, and monthly Bid-only/Ask-only counts.
9. Measures gaps over 10 minutes, one hour, and one day, and records the largest gaps.

## Interpretation rules

- `PASS` means no detected issues in the checks implemented by this script; it does not prove that Dukascopy has no additional source data.
- `PASS_WITH_WARNINGS` means the script completed but found items requiring review (for example duplicates, unmatched Bid/Ask timestamps, invalid OHLC, or unclassified gaps).
- `FAIL` means one or both sides have no CSV files, or one or more discovered files could not be read or lacked required columns.
- Every gap is measured and classified against the session calendar. For 2026, use the archived official Dukascopy XAU/USD break schedule; outside 2026, the documented OPM calendar proxy is used. Any `UNCLASSIFIED` gap remains a review item. Gap endpoints must correspond to the actual adjacent source timestamps.
- The timestamp-set comparison uses one deterministic representative per timestamp only after all duplicate and OHLC-conflict statistics are recorded. The source CSVs remain unchanged.
- Monthly figures count rows with valid timestamps; invalid-timestamp rows are reported separately and are not silently included in a calendar month.

## Explicit scope limits

This script audits raw M1 Bid/Ask CSVs and classifies observed gaps against the configured session calendar. It does **not** yet certify:

- M5/M15/H1/H4/D1/W1 aggregation against raw M1;
- Parquet-to-CSV row-level equivalence;
- whether all possible Dukascopy history has been downloaded;
- market-calendar classification of missing intervals;
- strategy profitability or backtest performance.

Those checks must be implemented as separate deterministic gates after the raw M1 audit and after the actual processed-data directory/schema is confirmed. Do not mark the archive `DATA_AUDITED` or begin profitability backtests solely because this script returns `PASS`.

## Validation performed on the script

The script was syntax-checked and run against temporary synthetic CSV fixtures containing matched and unmatched timestamps, duplicate timestamps, and conflicting OHLC values. The test confirmed that the Anti-Join and duplicate-conflict warnings are emitted. This is a code-path test only; the actual Freebuff workspace archive has not yet been audited by this script.
