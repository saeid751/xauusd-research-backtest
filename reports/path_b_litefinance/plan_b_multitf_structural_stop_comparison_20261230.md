# Plan B: M1 / M5 / M30 structural-stop comparison (2026-12-30)

## Scope and reproducibility

- Repository: `saeid751/xauusd-research-backtest`
- Research branch: `research/plan-b-multi-tf-structural-stops-20261230`
- Final code commit: `1692a4f3cccf711c5db3bd181ac6a8da45a1e9d9`
- Workflow run: [52691844774](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52691844774) — **success**
- Output artifact: `plan-b-multitf-structural-stops-20261230`, ID `18216930177`
- Artifact ZIP SHA-256: `8207914ecf9de7f977a463b293405f9fd384168c4487e858e84325d2c59eacf8`
- Classic-pattern event source artifact ID: `18063278630`; ZIP SHA-256: `4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603`
- Frozen 767-chain CSV SHA-256: `98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb`
- LiteFinance archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`

The 767-chain universe was not regenerated or changed: 596 DEV and 171 VAL. The 1,529,491-event archive was reduced to the 1,371 unique event rows referenced by these chains. The 2025+ lockbox was not loaded.

## Method

Each chain keeps its original M1 breakout, direction, split, and next-eligible-M1-open entry. Only the structural stop anchor changes:

1. M1 pattern-extreme anchor.
2. M5 pattern-extreme anchor.
3. M30 pattern-extreme anchor.

For each timeframe, the anchor is the lowest pattern pivot for LONG or highest pattern pivot for SHORT. The stop buffer is 0.25 × ATR(14) from that same timeframe. ATR is an SMA of True Range sampled on that timeframe's breakout candle, with no backfill. The stop-distance filter remains 0.5–2.0 of that same timeframe's ATR. No risk cap was relaxed.

Each timeframe is replayed independently per split and TP (1R/2R/3R), with one global position, at most two trades per New York day, a -2R daily stop, 16:00 New York exit, 240 M1-bar maximum hold, stop-first resolution, and gap-aware BID OHLC execution.

## Data integrity and tests

- 108 monthly M1 source files; 3,211,071 M1 rows.
- Derived complete bars: 640,570 M5 and 104,711 M30.
- Cross-month duplicates: 11 groups / 11 excess rows; all were identical duplicates, with no conflicting OHLC groups.
- New structural-stop tests: 4/4 passed.
- Existing portfolio simulator tests: 22/22 passed.
- The first two workflow attempts failed before the replay (a literal newline in the audit dictionary, then a missing package import path); both were corrected. The third attempt exposed a valid closed-session case where the next M1 bar was absent at the exact expected minute. The code was corrected to use the simulator's existing 180-second next-eligible-bar tolerance. The final run passed all tests and completed the replay.

## Full account-level replay results

| Split | Stop TF | TP | Trades | Expectancy (R) | PF | Total (R) | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | M1 | 1R | 5 | +0.600 | 4.00 | +3.0 | -1.0 |
| DEV | M1 | 2R | 5 | -0.400 | 0.50 | -2.0 | -3.0 |
| DEV | M1 | 3R | 5 | -0.200 | 0.75 | -1.0 | -3.0 |
| VAL | M1 | 1R/2R/3R | 1 | -1.000 | 0.00 | -1.0 | -1.0 |
| DEV | M5 | 1R/2R/3R | 0 | n/a | n/a | 0.0 | 0.0 |
| VAL | M5 | 1R/2R/3R | 0 | n/a | n/a | 0.0 | 0.0 |
| DEV | M30 | 1R/2R/3R | 1 | -0.589 | 0.00 | -0.589 | -0.589 |
| VAL | M30 | 1R/2R/3R | 1 | -1.000 | 0.00 | -1.0 | -1.0 |

The single M30 DEV trade exited at the 16:00 New York time cutoff; the M30 VAL trade hit its stop. These samples are too small for a performance conclusion.

### Stop-distance bottleneck

Median structural risk distance, measured in the matching timeframe's event-time ATR:

| Stop TF | DEV median | DEV 90th pct | VAL median | VAL 90th pct | Risk-eligible DEV | Risk-eligible VAL |
|---|---:|---:|---:|---:|---:|---:|
| M1 | 4.54 ATR | 8.34 ATR | 4.80 ATR | 7.54 ATR | 8/596 | 1/171 |
| M5 | 4.23 ATR | 7.87 ATR | 4.25 ATR | 6.11 ATR | 0/596 | 0/171 |
| M30 | 3.72 ATR | 7.03 ATR | 3.92 ATR | 6.70 ATR | 1/596 | 1/171 |

The M1 replay reproduces the previous controlled ATR-timing replay (5 DEV trades and 1 VAL loss). The M5/M30 pattern-extreme anchors are even less usable under the existing 2-ATR maximum. The bottleneck is not a missing execution signal: the pattern's full extreme is typically several same-timeframe ATRs away from entry.

## Additional eligibility-only diagnostic: latest opposing pivot

A separate, non-replayed diagnostic was computed from the same 1,371 referenced event rows. Instead of the most extreme pivot in the whole formation, it selects the latest opposing swing pivot in the pattern sequence (for example, the right shoulder / latest bottom or top). ATR and entry prices are unchanged from the verified replay artifact.

| Stop TF | DEV eligible | VAL eligible | DEV median risk | VAL median risk |
|---|---:|---:|---:|---:|
| M1 | 39/596 (6.5%) | 11/171 (6.4%) | 3.61 ATR | 3.64 ATR |
| M5 | 39/596 (6.5%) | 7/171 (4.1%) | 3.35 ATR | 3.08 ATR |
| M30 | 56/596 (9.4%) | 11/171 (6.4%) | 2.98 ATR | 3.18 ATR |

This is **eligibility screening only**, not a backtest. It suggests that the latest opposing pivot may be a more practical protective-stop definition, particularly on M30, but most signals still exceed the unchanged 2-ATR cap. Do not interpret these counts as additional trades or evidence of profitability. A full account replay of this alternative anchor has not yet been run.

## Conclusion

The full-pattern-extreme stop anchor is not viable for the frozen confluence universe under the existing 0.5–2.0 same-timeframe-ATR risk contract: M5 yields no trades, M30 yields only one per split, and M1 reproduces the previous sparse replay. Do not widen the risk cap merely to create trades.

The most defensible next experiment is a controlled full replay of the **latest opposing pivot** anchor, keeping the 767 chains, entries, account rules, and 0.5–2.0 ATR risk filter fixed. It must be assessed on DEV first; VAL remains a holdout, not a tuning target.

## Limitations

BID-only OHLC proxy; no ASK, spread, slippage, commissions, swap, tick-level path, or partial fills. No nested walk-forward, confidence intervals, DSR, PBO, WFE, or multiple-testing correction. R is reported without applying 0.5% account sizing or account-currency conversion. **No profitability claim is justified.**
