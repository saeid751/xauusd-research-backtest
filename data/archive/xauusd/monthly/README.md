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

## Current status (2026-12-10)

This directory currently contains only this README. The monthly bundle files have not yet been transferred here. GitHub Actions execution is blocked by the account billing/spending-limit error, so the approved recovery jobs have not run. Do not treat this directory as a complete archive or run the 120/21-month backtest until all 141 bundles pass the audit.
