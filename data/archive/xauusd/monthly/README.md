# XAUUSD monthly archive (flat layout)

This directory is the canonical flat-folder destination for the combined archive:
- 120 ten-year source bundles: 2016-12 through 2026-11
- 21 recovery source bundles: 2025-03 through 2026-11
- 141 source bundles total, with overlapping months retained as separate named bundles in this same directory.

Expected filename patterns:
- `xauusd-YYYY-MM.tar.gz` for ten-year-only months
- `xauusd-YYYY-MM-ten_year.tar.gz` for ten-year versions of overlap months
- `xauusd-YYYY-MM-recovery_21m.tar.gz` for recovery versions of overlap months

Do not commit incomplete or unverified bundles. Before accepting any bundle, verify its manifest, Bid/Ask hashes, row counts, timestamp alignment, OHLC validity, session coverage, and research eligibility. Preserve all original bytes; corrections must be versioned separately.

The strict audit and combined backtest commands are documented in `docs/FLAT_ARCHIVE_AUDIT.md`.

## Live status (2026-12-10)

The folder is **NOT COMPLETE**. At the audited branch head it contains:
- `README.md` — this file
- `test-direct.txt` — 0 bytes (test placeholder)
- `test-upload.txt` — 0 bytes (test placeholder)
- `xauusd-2016-12.tar.gz` — 103 bytes; not verified and not accepted as a monthly source bundle

Therefore, **0 of the required 141 source bundles are verified in this folder**. Do not run the 120/21-month archive audit or backtest against these placeholders.

The GitHub Release `xauusd-archive-10year-2026-12-10` contains only two 68-byte test assets, not the 10-year archive. The recovery Release `xauusd-recovery-21m-2025-03_2026-11-v1` has no assets. The private Kaggle dataset currently lists six metadata/probe files and no monthly archive bundles.

A prior partial-run report records 112 ten-year months and a separate 20-month recovery sample, but those source bundles are not present in this GitHub folder. The corresponding backtest reports are marked `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED`; their metrics are not valid full-range results.

GitHub Actions is currently blocked by the account billing/spending-limit error. No payment or spending-limit change is authorized. The Freebuff workspace has not been directly accessible from this execution environment; its existing local source files must be inventoried before any new download.