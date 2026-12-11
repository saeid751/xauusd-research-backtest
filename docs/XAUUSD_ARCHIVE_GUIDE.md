# XAUUSD archive guide

## One canonical candle-data directory

All durable XAUUSD candle files belong in this single flat directory:

`data/output/xauusd_all/`

Do not create parallel durable candle stores under `data/xauusd/`, `data/raw/`, `data/processed/`, or separate 10-year / 21-month archive folders. Local extraction staging may exist temporarily but is Git-ignored and is not a second archive.

## Canonical source

- Instrument: XAUUSD (Gold vs US Dollar), not XAUUSDT.
- Source: Dukascopy XAU/USD, Bid and Ask kept separate.
- Base timeframe: M1, UTC epoch milliseconds.
- Completed archive: 283 calendar months, 2003-05 through 2026-11.
- Inventory at the 2026-12-11 audit: 566 completed-month M1 CSVs, 2 partial December 2026 M1 CSVs, monthly compressed source bundles, manifests, hashes and QC reports (697 files total; 1,254,594,690 bytes).
- December 2026 is partial and must not be treated as a complete month or included in full-month backtests.
- The 120-month and 21-month windows are date-filtered views of this same archive. Never duplicate or concatenate the 21-month subset on top of the 120-month window.

## Derived timeframes

The memory-bounded builder is `scripts/build_xauusd_timeframes_flat.py`. It reads one monthly Bid/Ask pair at a time and supports:

- M5
- M15
- H1
- H4
- D1
- W1 (Monday anchored; stitched across month boundaries)
- MN1 (UTC calendar-month anchored)

Derived Bid and Ask files must be written flat into `data/output/xauusd_all/`, alongside the raw M1 source. Every derived bar retains `source_m1_count`, `expected_m1_count` and `is_complete`. Only complete bars are eligible for research; incomplete bars remain for audit. Never forward-fill or synthesize candles.

See `docs/TIMEFRAME_BUILD_GUIDE.md` and `docs/DATA_POLICY.md` for build and validation details.

## Verified cleanup decisions

- The former `data/xauusd/2025/01/` Bid/Ask files were invalid 977-byte, 20-row samples with identical hashes and have been deleted. Their replacements in the canonical archive contain 38,280 rows per side, distinct SHA-256 values and QC PASS.
- The former `data/xauusd/2026-12/manifest.json` was an older Dec 1-4 snapshot and has been deleted. The canonical archive root has the later Dec 1-10 partial snapshot and explicitly marks it partial / not QC-passing for full-history use.
- The former `data/xauusd/manifest.csv` covered only nine 2026 months and has been deleted; the 283-month canonical manifest is authoritative.

## Gap policy snapshot (2026-12-11)

- 10-year window (2016-12 through 2026-11): 195 missing expected-open M1 minutes across 81 gap runs. These remain explicit; no candles are fabricated.
- 21-month window (2025-03 through 2026-11): zero missing expected-open M1 minutes.
- The 21-month derived output has two incomplete W1 terminal boundary bars (one Bid and one Ask); they are retained for audit and excluded from complete-bar research.

A successful build or backtest run does not itself certify a profitable strategy. Data completeness, timeframe manifests, gap classification, execution assumptions and out-of-sample tests remain separate gates.
