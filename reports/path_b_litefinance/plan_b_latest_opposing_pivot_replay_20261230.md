# Plan B — OHLC-verified latest opposing pivot replay (2026-12-30)

## Final corrected execution

- Primary workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52696691692
- Redundant duplicate workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52696672438
- Branch: `research/plan-b-multi-tf-structural-stops-20261230`
- Final code/test commit: `eabc37e7d66f5aaca4b6f0ea84821231afcd30e4`
- Output artifact ID: `18218945239`; size 144,839 bytes; ZIP SHA-256 `81521c7d18ca8f7b8cecdd7fe962ce62b942923e91b05331e3a1157eb3f2fbcb`.
- Frozen 767-chain CSV SHA-256: `98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb`.
- Classic event CSV SHA-256: `9a2bcb373257978db101424d48a350081f370f669d30925262e658aa163961b5`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Tests: 7 new OHLC-pivot tests + 22 portfolio regression tests = 29 passed.
- Fixed universe: 767 chains; DEV 596, VAL 171.
- Selected references: 2,301 (767 × M1/M5/M30).
- Classic events: 1,529,491 rows.
- M1 source: 108 files, 3,211,071 rows; 11 identical cross-month duplicate groups / 11 excess rows; no conflicting duplicate groups.
- Rebuilt timeframe row counts exactly matched the original detector audit: M1 3,211,071; M5 640,570; M15 211,938; M30 104,711; H1 51,116; H4 10,092; D1 2,322.
- 2025+ lockbox was excluded.

## Correction applied

The earlier replay hard-coded pivot sequences by pattern name. That is invalid for triangles because the detector allows either alternating starting side. The corrected replay now:

1. Reconstructs M1/M5/M30 bars using the original detector's exact resampling rules and split boundaries.
2. Checks each stored pivot index against the matching timeframe/split bar array.
3. Requires the stored pivot price to match exactly one of that bar's High or Low (absolute tolerance (10^{-5})); ambiguous or unmatched pivots fail closed.
4. Confirms the first/last pivot timestamps and confirmation index/time against the reconstructed bars.
5. Validates the OHLC-derived sequence against the actual pattern family. Ascending/descending triangles accept both `HLHL` and `LHLH`.
6. Selects the last actual Low for LONG or last actual High for SHORT.

### Measured effect of the prior triangle assumption

Across the 585 selected triangle references:
- Ascending triangles: 263 total; 150 actually begin `LHLH`, not the old assumed `HLHL`.
- Descending triangles: 322 total; 185 actually begin `HLHL`, not the old assumed `LHLH`.
- 335 of 585 triangle protective anchors changed.
- Across all 2,301 references, 335 anchors changed, 333 pivot indices changed, and 284 eligibility classifications changed.
- Overall eligible references fell from 348 under the provisional sequence assumption to 195 after OHLC verification. The provisional classification had 92 below-minimum and 8 wrong-side cases; corrected selection produced 2,103 above-maximum cases, 195 eligible cases and 3 entry-gap cases.

This confirms the previous triangle issue was material, not cosmetic. The provisional performance table is superseded by this report.

## Corrected account-level replay

Rules held fixed:
- Same frozen 767-chain universe and DEV/VAL split.
- Stop anchor: latest opposing confirmed swing pivot in its own timeframe.
- Buffer: 0.25 × same-timeframe event ATR. Important: the original detector stores this ATR at the event confirmation bar, not at the breakout bar.
- Stop-distance gate: 0.5–2.0 same-timeframe ATR; no relaxation.
- Entry: frozen next M1 open, with up to 180 seconds allowed for session reopening.
- One global position per split/stop variant; maximum two trades per New York day; daily stop -2R; 16:00 New York exit; maximum 240 M1 bars; stop-first and gap-aware BID OHLC execution.

| Stop TF | Split | TP | Eligible before portfolio | Trades | Win rate | Expectancy (R) | PF | Total R | Max DD (R) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 | DEV | 1R | 48 | 25 | 56.0% | +0.120 | 1.273 | +3.00 | -2.00 |
| M1 | DEV | 2R | 48 | 25 | 28.0% | -0.160 | 0.778 | -4.00 | -7.00 |
| M1 | DEV | 3R | 48 | 25 | 28.0% | +0.120 | 1.167 | +3.00 | -6.00 |
| M1 | VAL | 1R | 12 | 10 | 50.0% | 0.000 | 1.000 | 0.00 | -3.00 |
| M1 | VAL | 2R | 12 | 10 | 30.0% | -0.100 | 0.857 | -1.00 | -6.00 |
| M1 | VAL | 3R | 12 | 10 | 30.0% | +0.200 | 1.286 | +2.00 | -6.00 |
| M5 | DEV | 1R | 62 | 25 | 52.0% | +0.024 | 1.057 | +0.60 | -5.40 |
| M5 | DEV | 2R | 62 | 25 | 36.0% | -0.040 | 0.923 | -1.00 | -5.35 |
| M5 | DEV | 3R | 62 | 25 | 36.0% | +0.021 | 1.039 | +0.51 | -5.22 |
| M5 | VAL | 1R | 12 | 3 | 66.7% | +0.333 | 2.000 | +1.00 | -1.00 |
| M5 | VAL | 2R | 12 | 3 | 66.7% | +0.613 | 2.838 | +1.84 | -1.00 |
| M5 | VAL | 3R | 12 | 3 | 66.7% | +0.946 | 3.838 | +2.84 | -1.00 |
| M30 | DEV | 1R | 44 | 12 | 75.0% | +0.189 | 1.754 | +2.26 | -2.00 |
| M30 | DEV | 2R | 44 | 12 | 75.0% | +0.314 | 2.254 | +3.76 | -2.00 |
| M30 | DEV | 3R | 44 | 12 | 75.0% | +0.264 | 2.054 | +3.16 | -2.00 |
| M30 | VAL | 1R | 17 | 6 | 50.0% | +0.272 | 2.195 | +1.63 | -1.07 |
| M30 | VAL | 2R | 17 | 6 | 50.0% | -0.063 | 0.724 | -0.38 | -1.07 |
| M30 | VAL | 3R | 17 | 6 | 50.0% | -0.063 | 0.724 | -0.38 | -1.07 |

## Interpretation

- M30 is the strongest *descriptive* variant in DEV: 12 trades, expectancy +0.314R at TP2, PF 2.25.
- M30 TP1 is positive in both DEV and VAL, but only 12 DEV and 6 VAL trades. This is far too small to establish an edge.
- M5's positive VAL results are only 3 trades; they are not meaningful validation.
- M1 is inconsistent across TP choices and VAL.
- The dominant constraint remains the stop-distance cap: 2,103/2,301 references exceed 2.0 same-timeframe ATR. Only 195 are eligible; 3 more lack an entry within the permitted session-reopen window.
- Do not loosen the risk cap merely to increase the trade count.

## Stop-distance bottleneck diagnostics

Among the 766 references per timeframe with an eligible entry price (one per timeframe had no M1 entry within 180 seconds), the median structural stop distance was still wider than the 2.0 ATR ceiling:

| Stop TF | Median stop distance | 75th percentile | 90th percentile | Eligible |
|---|---:|---:|---:|---:|
| M1 | 3.49 ATR | 4.41 ATR | 5.48 ATR | 60 / 767 |
| M5 | 3.12 ATR | 4.22 ATR | 5.66 ATR | 74 / 767 |
| M30 | 2.94 ATR | 3.75 ATR | 4.88 ATR | 61 / 767 |

Eligibility by pattern family across all three timeframes:
- Descending triangle: 63 / 322 (19.6%).
- Cup and handle: 33 / 144 (22.9%).
- Ascending triangle: 35 / 263 (13.3%).
- Double bottom: 32 / 615 (5.2%).
- Double top: 28 / 537 (5.2%).
- Head and shoulders: 4 / 124 (3.2%).
- Inverse head and shoulders, triple tops and triple bottoms: 0 eligible in this sample.

This quantifies the main bottleneck: the current structural anchors are generally too far from entry relative to their own timeframe ATR. It is not evidence that the stop cap should be relaxed. If a further research branch is opened, the next hypothesis should be a separately specified protective-anchor family (for example, a nearer confirmed swing plus structural invalidation), tested as a new hypothesis with the same frozen universe—not a post-hoc relaxation of the 2 ATR cap.

### M30 TP1 trade composition check

The small positive M30 TP1 aggregate is not uniform across pattern families:
- DEV (12 trades): double bottom 3 trades, mean +0.497R; descending triangle 2, +0.553R; head-and-shoulders 1, +1.000R; ascending triangle 3, -0.111R; double top 1, -1.000R; cup-and-handle 2, 0.000R.
- VAL (6 trades): double bottom 2, +1.000R; ascending triangle 2, +0.352R; descending triangle 2, -0.536R.

These are tiny subgroup counts. They do not establish that any individual pattern family is profitable; they show why the aggregate M30 result needs much larger independent validation.

## Research limitations

This is not a profitability certification:
- BID-only OHLC; no ASK, spread, slippage, commissions, swap or tick path.
- ATR is from the event confirmation bar, as produced by the source detector.
- VAL samples are tiny and remain descriptive, not a basis for model selection.
- No nested walk-forward, confidence intervals, DSR, PBO, WFE, or multiple-testing correction.
- No 0.5% account-risk sizing or account-currency conversion.
- No 2025+ lockbox observations used.

## Operational incident — duplicate execution

Two push-triggered workflow runs were created because the script and test file were committed separately while the workflow triggers on either path. Both runs completed successfully with the same summary, but the second was redundant. Each run downloaded the 201,351,975-byte event artifact and the 79,310,569-byte raw source archive. Combined, this caused approximately 561,325,088 bytes of repeated transfer (about 535 MiB), in addition to the earlier repeated-download incident documented in the prior report. This was avoidable and is the assistant's responsibility. The first artifact was not downloaded again; only the second run's artifact was retrieved for inspection.

No further workflow run or source download is planned. `main` was not modified or merged.
