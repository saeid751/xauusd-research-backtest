# Reusable Lessons and Decisions

This file is the cross-project memory. Add dated entries when a decision is validated or a failure teaches a reusable lesson.

## 2026-12-06 — Multi-market workflow

- Build one shared acquisition, normalization, quality, research, and backtest framework; use market-specific adapters.
- XAUUSD remains the first reference market. Do not start a profitability backtest on incomplete history.
- Run extraction and strategy-specification/tool preparation in parallel. Do not present technical code tests on partial data as evidence of strategy profitability.
- Default historical target for later markets is 10 years, subject to source coverage, instrument inception, licensing, and verified data quality.
- After an adapter/source method has been validated, do not repeat unnecessary tiny trial downloads for every new symbol. Perform one minimal compatibility/schema check, then a resumable full-range extraction with checkpoints.
- Keep raw data immutable and separate from processed data.
- Record every source, symbol mapping, timezone, timeframe, date range, row count, gap classification, checksum, script version, and commit.
- Do not mark an archive complete just because a script finished or a ZIP exists.
- Distinguish no-data/closed-market intervals from actual missing data. Never fill gaps with fabricated OHLC.
- Distinguish index, futures, CFD, spot, and exchange-traded instruments even when they share similar tickers.
- Do not claim a GitHub Release asset was uploaded unless its actual asset URL and size are verified.
- A matching row count does not prove matching timestamps or OHLC. Compare keys and all OHLC fields.
- A resampled weekly label does not prove the candle is complete. Verify interval boundaries, first/last source timestamps, and source-bar counts.
- Spread statistics must use aligned Bid/Ask timestamps and must be attributed to their actual feed; do not assume one broker's spread equals another broker's.
- Preserve detailed reports in GitHub; keep large raw data in a versioned archive/release/object storage with verified checksums.

## XAUUSD-specific decisions to preserve

- Main research instrument is XAUUSD (not XAUUSDT).
- User's broker is LiteFinance MT5; its feed is for later comparison, not direct assumption of equivalence with Dukascopy.
- Previously agreed source plan: Dukascopy via dukascopy-node as the main historical source, subject to independent coverage validation.
- M1 Bid and Ask are stored separately. UTC is the canonical timezone.
- M1 begins on 2003-05-05 in the current source/tool specification; D1 is required directly from the source for earlier dates. Do not fabricate pre-M1 D1 from nonexistent M1.
- M5/M15/H1/H4 are derived from M1; W1 construction and boundaries require explicit audit.
- User prefers free sources where possible and requires prior approval before expensive downloads/installs or large irreversible operations.
- Current repository: `saeid751/xauusd-research-backtest`; primary issue #1 tracks XAUUSD work.

## Failure patterns to avoid

- Repeatedly asking the user to download the same files or re-run already completed checks.
- Calling a dataset complete without row-level coverage and gap evidence.
- Confusing calendar-day absence with weekend closures.
- Reporting inconsistent counts without reconciling source filters and counting methods.
- Assuming an AI summary means the underlying workspace file was independently inspected.
- Assuming GitHub connector can upload binary Release assets or trigger Actions merely because it can write text files.
- Repeating trial slices after the downloader, schema, and quality checks have already been validated.
- Running a strategy search over many parameter combinations without out-of-sample controls and multiple-testing correction.

## Change log

- 2026-12-06: Initial reusable lessons consolidated from XAUUSD work and the multi-market expansion decision.