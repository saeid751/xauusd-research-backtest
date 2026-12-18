# XAUUSD March 2026 — ICT FVG midpoint-retest experiment

**Execution status:** Completed successfully in GitHub Actions.  
**Workflow run:** [#23](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48173422800)  
**Execution commit:** `49a982d85317d6c10f444acc9c80c9bed7b7462e`  
**Trade-level artifact:** [Download JSON artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48173422800/artifacts/16221924391)  
**Artifact expires:** 2027-03-08.

## Data provenance and integrity

- XAUUSD spot, M1, March 2026, UTC.
- Bid rows: 38,220; Ask rows: 38,220; common timestamps: 38,220.
- Bid SHA-256: `bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b`.
- Ask SHA-256: `cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc`.
- The script reads the two immutable Git blobs with `git cat-file`, recomputes both SHA-256 digests and checks exact timestamp alignment. No download is performed.

## Exact hypothesis tested

A three-candle bullish/bearish FVG is detected on the close of the third candle:
- Bullish: current Bid low minus Bid high two candles earlier is at least 0.5 price points.
- Bearish: Bid low two candles earlier minus current Bid high is at least 0.5 price points.
- ATR: 14-bar simple mean of true range.
- Entry: limit order at the midpoint of the FVG; long fills use Ask and short fills use Bid. A gap-through limit fills at the opening quote.
- Setup expires after 60 bars; pending setup is cancelled if a missing M1 minute interrupts the sequence.
- Stop: beyond the far edge of the FVG by 0.25 ATR.
- Risk filter: 0.5–2.0 ATR.
- Target: 2R.
- One open position at a time.
- Long exits use Bid; short exits use Ask.
- If stop and target are both touched within one M1 bar, stop is assumed first. Stop/target gaps are filled at the opening executable quote.
- Remaining position is marked to the final month close.

## Results

| Metric | Result |
|---|---:|
| Trades | 505 |
| Wins / losses | 136 / 369 |
| Win rate | 26.93% |
| Gross PnL | **-98.4601 price points** |
| Profit factor | 0.8915 |
| Expectancy | **-0.12448R per trade** |
| Total R | -62.8619R |
| Maximum drawdown | 173.7270 price points |
| Long / short trades | 231 / 274 |
| TP / SL exits | 136 / 369 |
| Gap exits | 27 |

## Interpretation and limitations

This specific FVG midpoint-retest rule set was unprofitable on this March 2026 sample. It does not establish that FVG as a concept, ICT generally, or other filters are unprofitable. It is one month and one fixed parameterization; it is not an out-of-sample validation.

The model accounts for the observed Bid/Ask side when entering and exiting, but does **not** model additional slippage, commissions, swap/financing, latency, partial fills, or broker-specific execution. FVG threshold and other parameters were not optimized on this month. The 505-trade frequency is high and should be examined for setup clustering and practical trade limits before further interpretation.

## Verification

The same CI run also executed the March SMA baseline and uploaded both result artifacts. The separate regression workflow completed successfully on Python 3.11 and 3.12: 92 tests passed in each environment.

## Next controlled experiments

1. Keep this exact FVG specification and result frozen as the first ICT baseline.
2. Add liquidity-sweep and MSS hypotheses as separate tests, not retroactively mixed into this rule.
3. Test predeclared FVG filters (session, displacement, HTF direction) separately and in a small, fixed combination matrix.
4. Only after implementation checks, run the frozen rules over additional periods and preserve untouched validation/lockbox periods. Do not select a winner from March alone.
