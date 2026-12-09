# XAUUSD next execution stage — baseline backtest and ten-year archive

## Verified data boundary
The verified research bundle covers 2025-12-01 inclusive to 2026-12-01 exclusive (12 complete calendar months), not 21 continuous months. The earlier 2003 historical fragment is a separate discontinuous block and must never be concatenated as if continuous.

## Baseline backtest
The workflow `.github/workflows/xauusd-one-year-backtest.yml` runs an auditable M15 EMA20/EMA50 crossover baseline on the immutable, checksum-verified yearly Release. It uses next-M1-open execution, Ask for long entry/Bid for long exit, Bid for short entry/Ask for short exit, 1.5 ATR stop, 2R target, stop-first same-bar handling, NY killzones, maximum two entries per NY date and one concurrent position. Results are reported in R. Spread is embedded in Bid/Ask execution; it is not subtracted a second time. Three slippage scenarios (0, 0.05, 0.10 price units) are reported.

This is a baseline comparator only, not an ICT setup, and one year is not enough to establish a durable edge. The script emits a trade ledger and machine-readable metrics.

## Ten-year extraction
`.github/workflows/xauusd-ten-year-extraction.yml` plans exactly 120 calendar months. Default range is 2016-12-01 inclusive to 2026-12-01 exclusive, which aligns to the project's recent ten-year window and existing Dev/Validation/Lockbox design. Each month is an isolated matrix job (max four concurrent). For each month:
1. verify v2 Release first, then v1;
2. reuse and checksum-verify an existing asset without source download;
3. extract only if neither immutable Release exists;
4. run strict Bid/Ask monthly QC, publish a new immutable Release only after PASS, then re-download and verify it.

A pre-existing Release with missing/bad asset is a hard failure, never an overwrite or silent fallback. Failed months remain explicit; successful months are not re-downloaded. The workflow is manually dispatched only after the date range is confirmed.

## Required Freebuff execution
Freebuff should run unit tests, execute the one-year backtest workflow against the verified Release, then execute the ten-year workflow with the confirmed dates. It must not merge to main, delete or overwrite any data, or claim completion unless all 120 monthly jobs have finished and each month has a verified Release or a documented source-unavailable failure.
