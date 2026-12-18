# XAUUSD March 2026 — SMA baseline backtest

**Status:** Executed successfully in GitHub Actions; exploratory benchmark only.  
**Workflow run:** [#2](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48169129900)  
**Execution commit:** `30bf49694c7536721905c10b2e3c70a2efc6e174`  
**Report artifact:** [xauusd-march-2026-backtest-report](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48169129900/artifacts/16219609854)  
**Artifact retention:** 90 days from 2026-12-08.

## Data verification

- Instrument: XAUUSD spot, Dukascopy M1, March 2026, UTC.
- Bid rows: 38,220; Ask rows: 38,220.
- Common timestamps: 38,220; Bid-only: 0; Ask-only: 0.
- First timestamp: 2026-03-01 00:00 UTC.
- Last timestamp: 2026-03-31 23:59 UTC.
- Bid SHA-256: `bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b` — verified.
- Ask SHA-256: `cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc` — verified.
- Spread: min 0.100, median 0.790, mean 1.186, max 11.561.
- No raw data was downloaded or modified during this run.

## Strategy and execution model

- Benchmark: SMA(20) crossover using Bid close.
- TP: 50 price points; SL: 30 price points.
- Long: entry at Ask, exit at Bid. Short: entry at Bid, exit at Ask.
- Signal is acted on at the **close of the following M1 bar** (not its open).
- Intrabar high/low checks; if TP and SL are both touched in one bar, SL is assumed first.
- Any open position is force-closed at the final available close.
- No slippage, commissions, swap/rollover, session restrictions, news filter, daily loss limit, or risk-based position sizing.

## Results

| Metric | Result |
|---|---:|
| Total trades | 158 |
| Long trades | 95 |
| Short trades | 63 |
| Wins | 52 (32.9%) |
| Losses | 106 (67.1%) |
| Gross PnL | **-580.000 points** |
| Long PnL | -690.000 points |
| Short PnL | +110.000 points |
| Average win | +50.000 points |
| Average loss | -30.000 points |
| Profit factor | 0.818 |
| Total R (R = 30 points) | -19.333R |
| Expectancy | -0.122R/trade |
| Maximum drawdown | 830.000 points |
| TP hits | 52 |
| SL hits | 106 |

## Interpretation

This exact SMA(20), TP50/SL30 benchmark lost money on this one-month sample. It is **not** evidence that ICT or other price-action setups lack an edge. One month is not a valid out-of-sample proof and 158 trades from one market regime do not establish robustness.

The run confirms that the stored March Bid/Ask blobs can be read from Git history, their SHA-256 values match the month manifest, and the backtest executes end-to-end in GitHub Actions.

## Next research step

Keep this result as a baseline/control. Next, evaluate explicitly specified price-action/ICT hypotheses on the same March data as a pipeline smoke test, then repeat across longer independent periods before making any profitability claim. Do not tune parameters against this single month and call the result validated.
