# Plan B stop-anchor sensitivity — 2026-12-29

**Status:** COMPLETED; diagnostic sensitivity only, not a validated trading edge.  
**Branch:** `research/plan-b-stop-anchor-sensitivity-20261229`  
**Workflow run:** [52590114395](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52590114395)  
**Artifact:** [plan-b-stop-anchor-sensitivity-20261229](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52590114395/artifacts/18173382272)  
**Artifact SHA-256:** `82a07cb86fe6f83d8fd97840156b6da480544182c4e7cb8ecc8c200d6bc205ee`

## Scope and integrity

- Frozen signal universe: 767 M30→M5→M1 same-direction chains; 596 DEV and 171 VAL.
- LiteFinance XAUUSD_l M1 source archive verified at 79,310,569 bytes; SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- 108 M1 months (2016-01 through 2024-12) loaded; 3,211,071 unique rows after removing 11 identical cross-month duplicate timestamps; zero conflicting duplicate groups.
- 2025+ lockbox not loaded.
- Six unit tests passed; Python compilation passed.

## Fixed controls

Both stop policies used the same next-eligible-M1-open entry, 0.25 M1 ATR buffer, 0.5–2.0 M1 ATR risk-distance gate, 240 M1-bar max hold, one account-wide position, max two trades per New York day, daily stop -2R, 16:00 New York exit, and stop-first same-bar handling. TP scenarios were run separately at 1R, 2R and 3R.

The alternative `latest_protective_swing` policy means the last local directional swing among the event's already-confirmed pattern pivots. It does **not** rescan the entire M1 history for any newer swing after the pattern confirmation.

## Results

| Split | Stop anchor | TP | Trades | Win rate | Expectancy (R) | PF | Net R | Max DD (R) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | Pattern extreme | 1R | 7 | 85.7% | +0.714 | 6.00 | +5 | -1 |
| DEV | Pattern extreme | 2R | 7 | 42.9% | +0.286 | 1.50 | +2 | -2 |
| DEV | Pattern extreme | 3R | 7 | 42.9% | +0.714 | 2.25 | +5 | -2 |
| DEV | Last pattern swing | 1R | 25 | 56.0% | +0.120 | 1.273 | +3 | -2 |
| DEV | Last pattern swing | 2R | 25 | 28.0% | -0.160 | 0.778 | -4 | -7 |
| DEV | Last pattern swing | 3R | 25 | 28.0% | +0.120 | 1.167 | +3 | -6 |
| VAL | Pattern extreme | 1R | 1 | 0.0% | -1.000 | 0.00 | -1 | -1 |
| VAL | Pattern extreme | 2R | 1 | 0.0% | -1.000 | 0.00 | -1 | -1 |
| VAL | Pattern extreme | 3R | 1 | 0.0% | -1.000 | 0.00 | -1 | -1 |
| VAL | Last pattern swing | 1R | 9 | 44.4% | -0.111 | 0.800 | -1 | -3 |
| VAL | Last pattern swing | 2R | 9 | 22.2% | -0.333 | 0.571 | -3 | -6 |
| VAL | Last pattern swing | 3R | 9 | 22.2% | -0.111 | 0.857 | -1 | -6 |

## Interpretation

1. The pattern-extreme stop is a material bottleneck: the last-pattern-swing variant increased account-level trades from 7 to 25 in DEV and from 1 to 9 in VAL without widening the 0.5–2.0 ATR gate.
2. That increase did not establish an edge. All three VAL expectancy results remained negative; the DEV sample is only 25 trades and is not statistically conclusive.
3. No TP may be selected from VAL. These are three separate simulations over the same signal set, not independent samples.
4. The current confluence definition still demands a fresh same-direction breakout event on all three timeframes. It is not a general higher-timeframe regime + mid-timeframe setup + lower-timeframe trigger model.
5. The replay remains single-BID OHLC. It does not model ASK, spread, slippage, commissions, swap, or tick-level execution. The user's zero-spread configuration is not independently verified by this dataset.
6. This run does not apply the previously specified London/NY entry windows or NFP/CPI/FOMC ±15-minute exclusions, and does not apply 0.5% position sizing in account currency.
7. No nested walk-forward, confidence intervals, block bootstrap, DSR, PBO, WFE or multiple-testing correction has been run. The minimum 300 OOS trades is not met.

**Decision:** Keep the alternative stop as a research hypothesis only. Do not promote this confluence strategy to EA/live use. The next high-value work is to rebuild the event universe and directional pattern discovery, then replay with the full session/news/account contract before any profitability assessment.
