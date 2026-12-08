# XAUUSD March 2026 — Liquidity sweep → MSS → FVG retest sequence

**Execution:** GitHub Actions run [#47](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48175168356) — successful.  
**Code:** [research/ict_sweep_mss_fvg_march_2026.py](../../research/ict_sweep_mss_fvg_march_2026.py)  
**Trade-level JSON:** [workflow artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48175168356/artifacts/16222559668)  
**Data:** March 2026 XAUUSD M1; 38,220 aligned Bid/Ask rows; immutable Git blobs SHA-256 verified. No download.

## Exact ordered hypothesis

A trade is permitted only after this sequence, with no lookahead:

1. **Liquidity sweep:** wick beyond the prior 20 consecutive M1 bars' low/high, followed by a close reclaiming that level.
2. **Micro-MSS:** within 10 bars, a close beyond the prior five-bar opposing structure extreme.
3. **FVG:** within five bars after MSS, a same-direction three-candle FVG of at least 0.5 price units; all three candles must be consecutive M1 timestamps.
4. **Entry:** after FVG formation, midpoint limit retest within 60 bars. Long uses Ask; short uses Bid. Better opening price is used when the market opens through the limit.
5. **Risk:** stop beyond the original sweep extreme by 0.25 × ATR(14); accept only risk between 0.5 and 2.0 × ATR.
6. **Target:** 2R; one open position maximum.

Long exits use Bid and short exits use Ask. If stop and target both touch in one M1 bar, SL is assumed first. Gap-through exits fill at the opening executable quote. Pending stages are invalidated across missing M1 minutes. Slippage, commissions, swap/rollover, session filters, HTF bias and news filters are not modelled.

## Results — exploratory one-month sample

| Metric | Result |
|---|---:|
| Trades | 35 |
| Wins / losses | 9 / 26 |
| Win rate | 25.71% |
| Net PnL | **-37.2811 price units** |
| Profit factor | 0.7381 |
| Expectancy | **-0.2286R / trade** |
| Total R | -8.0000R |
| Maximum realized-equity drawdown | 54.7802 price units |
| Long / short trades | 19 / 16 |
| TP / SL exits | 9 / 26 |
| Gap exits | 0 |

## Interpretation

This ordered sweep → MSS → FVG retest combination was negative on March 2026. The result does not establish that the broader ICT model is ineffective; it rejects this specific parameterization on this sample. The four-trade sweep→MSS-only result must not be preferred merely because its PF was higher: its sample is too small to support inference.

## Engineering verification

The shared regression suite passed **97/97 tests on Python 3.11 and 97/97 on Python 3.12** in [run #238](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48175168398). Tests include ordered sweep/MSS/FVG timestamps, retest entry after FVG confirmation, and invalidation across missing M1 minutes.
