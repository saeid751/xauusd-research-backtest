# Plan A — Price Action Research Charter

## Purpose
Discover and validate testable XAUUSD_l price-action setups without assuming that any named method is profitable. Each method is independently specified, tested, and reported before any combination is considered.

## Separation
This project is XAUUSD research only. It is separate from the Iran-stocks project. The Plan A event-study screen under `plan_a_independent_hypothesis_tests_20261230` is retained as a separate baseline and must not be relabelled as a Brooks backtest.

## Research tracks
1. Known-hypothesis track: Al Brooks price-action concepts, operationalized into explicit causal contracts.
2. Shape-first discovery: discover price structures without imposing named setups.
3. Path-aware discovery: study M1 path, MFE/MAE, stop/target ordering and time-to-outcome.
4. Complementary methods such as Lance Beggs/YTC remain independent methods, not silently mixed into Brooks.

Each track has its own code, contracts, tests, experiment IDs, raw outputs and verdicts. Combinations receive separate C-series IDs and preserve parent experiment references.

## Timeframe roles
- H1: context and market regime.
- M15: structure and swing context.
- M5: primary bar-by-bar setup recognition.
- M1: execution path, intrabar stop/target ordering and time-based exits.

Signals are only available after the relevant bar closes. Execution must occur no earlier than the next observed M1 bar. Higher-timeframe values must be aligned by their actual availability time, never by bar-open timestamps that expose unfinished bars.

## Data and split policy
- Source: LiteFinance MT5 XAUUSD_l.
- Source archive: `LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz`.
- Pinned archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- DEV: 2016-01-01 through 2022-12-31.
- VAL: 2023-01-01 through 2024-12-31.
- Lockbox: 2025-01 onward; do not read for tuning or development selection.
- Preserve original data. No synthetic candles, forward fill, fabricated timestamps or silent gap repair.

## Execution and risk contract
- One position at a time per independently simulated candidate.
- Risk budget: 0.5% equity per trade.
- Structural stop from a confirmed swing/price-action invalidation level.
- Stop distance must be between 0.5 and 2.0 times the causal M5 ATR; otherwise reject the setup rather than moving the stop arbitrarily.
- Independent target variants: 1R, 2R and 3R.
- Maximum two entries per New York trading day; stop opening new trades after daily realized loss reaches -2R.
- Session windows: London 02:00–05:00 and New York AM 07:00–10:00, America/New_York local time.
- End-of-day exit at 16:00 New York local time.
- If stop and target are both touched within the same M1 bar, apply stop-first.
- Scheduled high-impact news exclusion (NFP/CPI/FOMC ±15 minutes) is mandatory before any candidate can be considered execution-ready. If a sourced calendar is unavailable, mark the run as incomplete; do not silently claim the exclusion was applied.

## Validation
Every experiment records source manifest, code revision, frozen parameters, data-quality audit, trade list, metrics, equity curve, errors, limitations and verdict. DEV is used for discovery and pre-registration. VAL is a holdout, not a tuning set. Multiple-testing correction, nested walk-forward and lockbox are required before any profitability conclusion.

## Current status
The 9-family Plan A event-study code is not an Al Brooks execution engine. The Brooks method contract and executable simulator are being developed separately. No setup is approved.
