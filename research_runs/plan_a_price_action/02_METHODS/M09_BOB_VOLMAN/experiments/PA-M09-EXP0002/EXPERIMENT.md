# PA-M09-EXP0002 — External-feed 70-tick bar acquisition pilot

Status: PILOT_PASS — DATA ACQUISITION ONLY. Results review: ../../../03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-M09-EXP0002/RESULTS_REVIEW.md. Workflow 52836367658; artifact 18276725646.

## Objective
Verify the acquisition and deterministic aggregation of XAUUSD quote ticks into complete 70-tick bars, as required to progress beyond the existing M1 OHLC proxies for Bob Volman.

## Data source and boundary
- Provider: Dukascopy public historical quote feed through dukascopy-node v1.52.0.
- Instrument: Dukascopy XAUUSD, not LiteFinance XAUUSD_l.
- Pilot window: 2024-01-15 00:00 UTC inclusive to 2024-01-16 00:00 UTC exclusive.
- Tick data includes Bid and Ask quotes. Bars are aggregated from sequential quote updates; only complete 70-tick groups are retained.
- This is an external-feed feasibility pilot, not broker-native strategy evidence.

## Frozen aggregation
- Preserve provider row order; reject decreasing timestamps.
- Require positive Bid/Ask and Ask >= Bid.
- Exactly 70 sequential tick rows per bar.
- Preserve Bid and Ask OHLC, start/end timestamps and tick count.
- Drop and report an incomplete tail; never pad or fabricate ticks.
- Hash the exact source CSV and retain the aggregation manifest.

## Acceptance
At least one complete 70-tick bar, valid Bid/Ask, monotonic timestamps, exact 70 rows per bar and a successful reproducibility test. Empty or incomplete provider responses fail the pilot.

## Next stage
Only after pilot acceptance, extend the same pipeline to the DEV/VAL period in monthly chunks with per-month hashes, retry/gap manifests and 70-tick bar counts. Label all results external-feed robustness; do not merge them with LiteFinance broker-native M1 results.
