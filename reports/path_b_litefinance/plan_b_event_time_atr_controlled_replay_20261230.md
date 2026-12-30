# Plan B — frozen-universe event-time ATR replay

**Date:** 2026-12-30  
**Status:** Completed controlled replay; research proxy only  
**Branch:** `research/plan-b-atr-event-alignment-20261230`  
**Workflow run:** [52689911756](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52689911756) — success  
**Artifact:** `path-b-frozen-767-event-time-atr-replay-20261230` (ID `18215007844`, SHA-256 `73a0c16661af1f2f468a02f46a82e8dd2dd5ad74e33b8bbfb9b3e1f2bd79f86a`)

## Question tested

The pattern detector previously stored ATR at pivot confirmation, even when the breakout occurred later. This replay tests whether replacing that stale snapshot with ATR(14) from the M1 breakout candle changes stop eligibility or account-level results.

The corrected ATR is the 14-period simple rolling mean of True Range, sampled on the breakout candle. It is knowable at that candle's close; the simulator still enters on the next eligible M1 open.

## Frozen universe and source integrity

- Frozen chain artifact: workflow run `52575867967`, artifact `path-b-strict-confluence-portfolio-20261229`.
- Frozen CSV SHA-256: `98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb`.
- Exactly 767 chains: 596 DEV and 171 VAL. Candidate IDs, direction, split, timestamps and structural pivots were held fixed.
- Raw archive: `LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz`, 79,310,569 bytes.
- Archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- M1 input: 3,211,071 BID rows, 108 monthly files, 2016-01 through 2024-12.
- 11 cross-month duplicate timestamp groups / 11 excess rows; all had identical OHLC. Zero conflicting groups. Original monthly source files were not changed.
- 2025+ lockbox data was not used.

A separate fresh-discovery attempt produced 1,487 chains rather than the frozen 767. It was rejected as a non-comparable universe and is not included in the before/after results below.

## ATR change distribution

- 568 of 767 chain rows had a changed ATR value.
- Median corrected/baseline ATR ratio: 1.000.
- 5th–95th percentile ratio: 0.706–1.218.
- Mean ATR changed from 0.6063 to 0.5710 price units.
- The event-time ATR correction is causal and covered by tests for exact breakout-bar alignment, independence from future bars, and fail-closed behavior when the breakout bar is missing.

## Account replay comparison

The same account rules were used in both runs: one global position, next eligible M1 open, 0.25 ATR structural buffer, stop distance constrained to 0.5–2.0 M1 ATR, TP grid 1R/2R/3R, max two trades per New York day, daily stop -2R, 16:00 New York exit, stop-first and gap-aware BID OHLC execution.

| Split | TP | ATR version | Trades | Win rate | Expectancy | PF | Total R | Max DD |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| DEV | 1R | Confirmation snapshot | 7 | 85.7% | +0.714R | 6.00 | +5R | -1R |
| DEV | 1R | Breakout-bar ATR | 5 | 80.0% | +0.600R | 4.00 | +3R | -1R |
| DEV | 2R | Confirmation snapshot | 7 | 42.9% | +0.286R | 1.50 | +2R | -2R |
| DEV | 2R | Breakout-bar ATR | 5 | 20.0% | -0.400R | 0.50 | -2R | -3R |
| DEV | 3R | Confirmation snapshot | 7 | 42.9% | +0.714R | 2.25 | +5R | -2R |
| DEV | 3R | Breakout-bar ATR | 5 | 20.0% | -0.200R | 0.75 | -1R | -3R |
| VAL | 1R | Confirmation snapshot | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |
| VAL | 1R | Breakout-bar ATR | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |
| VAL | 2R | Confirmation snapshot | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |
| VAL | 2R | Breakout-bar ATR | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |
| VAL | 3R | Confirmation snapshot | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |
| VAL | 3R | Breakout-bar ATR | 1 | 0.0% | -1.000R | 0.00 | -1R | -1R |

### Stop-distance rejection

- DEV, TP=1R: `STOP_DISTANCE_ABOVE_MAX_ATR` increased from 499 to 507.
- DEV, TP=2R/3R: increased from 493 to 501.
- VAL: remained 144 for all three TP values.
- The unchanged VAL outcome is still only one losing trade, not a statistically useful validation sample.

## Conclusion

The ATR timestamp defect is real and is now corrected: event ATR is taken from the breakout candle, not the earlier pivot-confirmation candle. However, fixing it does **not** solve the low trade count. Under the frozen universe and unchanged 0.5–2.0 M1 ATR stop contract, DEV trades fell from seven to five and the number rejected for stops beyond 2 ATR rose. VAL remained one losing trade.

Therefore the primary bottleneck is still structural-stop eligibility under the M1 ATR cap, not simply ATR staleness. The cap was not loosened to manufacture more trades.

**No profitability claim is supported.** This remains a BID-only OHLC research proxy without ASK, spread, slippage, commissions, swap, tick-level path, nested walk-forward, confidence intervals, DSR, PBO, WFE or multiple-testing correction.

## Regression and artifact verification

- Frozen ATR replay unit tests: 3/3 PASS.
- Existing portfolio/confluence regression tests: 22/22 PASS.
- Final workflow: success.
- Uploaded artifact ZIP SHA-256: `73a0c16661af1f2f468a02f46a82e8dd2dd5ad74e33b8bbfb9b3e1f2bd79f86a`.
- Artifact contains the corrected 767-row ATR table, source manifest, before/after trade and skip CSVs, summary CSV and run audit JSON.

## Next research step

Test alternative protective-swing stop anchors separately from the ATR-timing correction. Any M5/M30 structural stop must be normalized by ATR from its own timeframe, not silently compared against M1 ATR. Keep the 767-chain universe fixed for a controlled comparison, then run account-level replay before considering any setup change.
