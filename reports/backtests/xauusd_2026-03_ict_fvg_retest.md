# XAUUSD March 2026 — ICT-style FVG retest baseline

**Execution status:** PASS — GitHub Actions run [#23](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48173422800)  
**Code:** [research/ict_fvg_march_2026.py](../../research/ict_fvg_march_2026.py)  
**Trade-level JSON:** [workflow artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48173422800/artifacts/16221924391)  
**Data:** March 2026 XAUUSD M1, 38,220 aligned Bid/Ask rows; immutable Git blobs; SHA-256 matched the month manifest. No data was downloaded or modified.

## Exact hypothesis tested

This is an isolated 3-candle Fair Value Gap (FVG) midpoint-retest hypothesis, not a complete ICT model.

- Bullish FVG: Bid Low of candle 3 > Bid High of candle 1.
- Bearish FVG: Bid High of candle 3 < Bid Low of candle 1.
- The three candles must be consecutive M1 timestamps; a missing minute/session closure invalidates any pending setup.
- Minimum gap size: 0.5 price units.
- ATR: 14-period simple average of Bid true range, available only after a full window.
- Entry: midpoint limit retest after the FVG candle has closed; long fills use Ask and short fills use Bid. A better opening price is used when the market opens through the limit.
- Setup expiry: 60 subsequent M1 bars.
- Stop: beyond the far FVG boundary by 0.25 × ATR.
- Risk filter: 0.5–2.0 × ATR.
- Target: 2R.
- Maximum one open position; no stacking.
- Long exits use Bid; short exits use Ask.
- If stop and target are both touched within one M1 bar, stop is assumed first.
- Stop/target gaps fill at the opening executable quote, not the stale stop/target price.
- Any position still open at month end is closed at the final executable close.

## Results — exploratory one-month sample

| Metric | Result |
|---|---:|
| Trades | 505 |
| Wins | 136 |
| Losses | 369 |
| Win rate | 26.93% |
| Net PnL | **-98.4601 price units** |
| Profit factor | 0.8915 |
| Expectancy | **-0.1245R / trade** |
| Total R | -62.8619R |
| Maximum realized-equity drawdown | 173.7270 price units |
| Long trades | 231 |
| Short trades | 274 |
| TP exits | 136 |
| SL exits | 369 |
| Gap exits | 27 |
| Month-end exits | 0 |

## Interpretation

Under these exact rules, the FVG midpoint-retest baseline was negative on March 2026. This is a useful falsification result for this parameterization; it is not proof that all FVG, ICT, or price-action methods are unprofitable.

The result is not OOS validation: it is one month, one instrument, one timeframe, and one fixed rule set. Slippage, commission, swap/rollover, session filters, higher-timeframe bias, liquidity sweeps, MSS/CHOCH, order blocks, and news filters are not included. Do not optimize the parameters against this month and label the result validated.

## Engineering verification

- The script verifies both raw Git blob SHA-256 hashes before parsing.
- Bid/Ask timestamps must match exactly; otherwise the run aborts.
- No FVG is formed across a missing M1 bar.
- Gap-through stop execution is modelled at the opening quote.
- Regression tests include a real synthetic FVG retest, no-lookahead timing, one-position constraint, gap invalidation, and stop-gap fill.
- GitHub Actions regression matrix: **92/92 tests passed on Python 3.11 and 92/92 on Python 3.12** in [run #223](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48173422924).

## Next independent experiments

Keep this run frozen as the FVG-only baseline. Test liquidity sweep and MSS/CHOCH as separate hypotheses, then test pre-registered combinations (for example sweep → MSS → FVG retest) without changing the baseline. Use longer independent date ranges for validation; this one-month result is only a pipeline smoke test.
