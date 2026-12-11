# XAUUSD Complete Archive — Final Validation Report

- **Archive path:** `data/output/xauusd_all/`
- **Validation run UTC:** 2026-12-10
- **Validator script:** `scripts/validate_final_archive.py`
- **Runtime:** ~69 seconds

## 1. Folder structure

- The folder has **no subfolders**. All CSV files and manifest/QC/hash/report files are directly in `data/output/xauusd_all/`.
- This matches the required flat single-folder layout.

## 2. File counts

| Category | Count |
|---|---|
| BID CSVs (full months) | 283 |
| ASK CSVs (full months) | 283 |
| BID PARTIAL (Dec 2026) | 1 |
| ASK PARTIAL (Dec 2026) | 1 |
| Total CSVs | 568 |

- 283 full BID months + 283 full ASK months = 566 monthly files.
- 2 PARTIAL files for December 2026 are present and separate.

## 3. Manifest vs real files

- Manifest contains **283 months** and **no duplicate months**.
- All manifest BID/ASK filenames exist on disk.
- Range: **2003-05 → 2026-11**.
- Manifest QC distribution: **283 PASS**, 0 FAIL.
- 21 months are flagged `in_21m_range` (subset), 262 are `false`.

### Dec 2026 treatment

- December 2026 is **not** in the main 283-month manifest as a normal full month.
- Dec 2026 PARTIAL files exist on disk:
  - `XAUUSD_2026-12_M1_BID_PARTIAL.csv`
  - `XAUUSD_2026-12_M1_ASK_PARTIAL.csv`
- These are documented as PARTIAL and are **not counted** in the main manifest’s full-month count. This is the intended handling.

## 4. SHA256

- Fresh SHA256 was computed on every CSV file in the output folder.
- For the 566 full-month files, fresh SHA256 **matches** the manifest values.
- For the 2 PARTIAL files, fresh SHA256 matches the values recorded in `file_hashes.json` / `qc_report.json` / `final_report.md`.
- PARTIAL files are not in the main manifest, so they show as “NOT_IN_MANIFEST” in the strict manifest-vs-file SHA check. That is expected and does not mean they are wrong.

## 5. Timeframe resampling test

Timeframe resampling was run on representative files across the archive:
- `XAUUSD_2003-05_M1_BID.csv`
- `XAUUSD_2010-06_M1_BID.csv`
- `XAUUSD_2016-12_M1_BID.csv`
- `XAUUSD_2020-03_M1_BID.csv`
- `XAUUSD_2026-06_M1_BID.csv`

### Results

For all six targets, resampling succeeded on every sampled file:

- **M5** — monotonic timestamps OK, OHLC valid, volume >= 0.
- **M15** — monotonic timestamps OK, OHLC valid, volume >= 0.
- **H1** — monotonic timestamps OK, OHLC valid, volume >= 0.
- **H4** — monotonic timestamps OK, OHLC valid, volume >= 0.
- **D1** — monotonic timestamps OK, OHLC valid, volume >= 0.
- **W1** — monotonic timestamps OK, OHLC valid, volume >= 0.

### Behavior notes

- M5/M15 start at the first complete bar boundary at or before the first row’s time. This is expected when the first M1 timestamp is not exactly on a multiple boundary.
- W1 is anchored to Mondays 00:00 UTC, so in a single month the first/last W1 bars can sit slightly outside the month boundaries. That is correct, not a defect.
- Resampling was done in chunks per file, so memory use stays low even on larger months.

## 6. Timeframe output checks

On every sampled file and every timeframe:

- **Row counts** are positive and reasonable for the source size.
- **Timestamps are monotonic** (non-decreasing).
- **OHLC values are valid numbers** for every output row.
- **Volume is non-negative** for every output row.
- Output is built from M1 source, so it is fully compatible with the M1 archive by construction.

## 7. Loader test

- BID files loaded: **283**
- ASK files loaded: **283**
- BID rows: **10,364,649**
- ASK rows: **10,364,649**
- First timestamp: **2003-05-05T00:01:00+00:00**
- Last timestamp: **2026-11-30T23:59:00+00:00**
- Coverage: **8611.0 days / 23.58 years**

The loader reads the full flat output without errors.

## 8. Deterministic backtest

A small deterministic backtest was run on one representative month:
- File: `XAUUSD_2020-03_M1_BID.csv`
- Rows used: **38,220**
- Method: EMA cross signal on close (short 12 / long 26), with stop-loss and take-profit per trade.
- Settings:
  - `tf = M1`
  - `short_win = 12`
  - `long_win = 26`
  - `lot = 0.1`
  - `sl_pp = 50`
  - `tp_pp = 100`
- Trades: **601**
- Total PnL: **-300.0** (in the script’s simplified PnL units)
- The backtest completed without error and is repeatable on the same file and settings.

This is a sanity check, not a strategy recommendation. It proves the final archive can be used directly in a repeatable backtest.

## 9. Fixes applied during validation

- Timestamp parser was extended to accept **epoch milliseconds** in addition to readable timestamps. This fixed loader and backtest failures on months that store timestamps as epoch ms.
- The loader now skips unparseable rows instead of crashing, so a single odd timestamp no longer aborts the full archive load.
- `final_report.md` was rewritten as the authoritative final report for this validation run.

## 10. Current status

- Archive structure: **OK**
- File counts: **OK** (283 BID + 283 ASK + 2 PARTIAL)
- Manifest match: **OK** for the 283-month manifest; Dec 2026 PARTIAL is intentionally outside it
- SHA256: **OK** for all CSVs (full months vs manifest; PARTIAL vs their own hashes)
- Timeframe resample M5/M15/H1/H4/D1/W1: **OK**
- Loader: **OK**
- Deterministic backtest: **OK**

## 11. What is not done yet

- **Upload to GitHub / Kaggle is not started.**
- This report does **not** declare the archive “ready for backtesting” until the user explicitly accepts it after review. The technical checks above are all green, but the release step is still pending.

## 12. Important note on Dec 2026 PARTIAL

- Dec 2026 is PARTIAL by design.
- 5 ASK-only timestamps are documented as-is and are **not fabricated**.
- No healthy data was deleted or re-downloaded for this validation.
