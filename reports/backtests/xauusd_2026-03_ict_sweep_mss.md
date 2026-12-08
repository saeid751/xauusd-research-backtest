# XAUUSD March 2026 — Liquidity sweep → micro-MSS baseline

**Execution:** GitHub Actions run [#33](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48174198763) — successful.  
**Code:** [research/ict_sweep_mss_march_2026.py](../../research/ict_sweep_mss_march_2026.py)  
**Trade-level JSON:** [workflow artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48174198763/artifacts/16223283650)  
**Data:** March 2026 XAUUSD M1; 38,220 Bid and Ask rows, exact timestamp alignment, SHA-256 verified against the committed manifest. No new download.

## Exact hypothesis

This is a deliberately narrow liquidity-sweep and micro-market-structure-shift (MSS) test.

- Liquidity range: prior 20 consecutive M1 bars.
- Bullish sweep: current Bid Low breaks below the prior 20-bar minimum, then Bid Close reclaims above that minimum.
- Bearish sweep: current Bid High breaks above the prior 20-bar maximum, then Bid Close reclaims below that maximum.
- Structure level: prior five-bar high for bullish MSS, prior five-bar low for bearish MSS.
- MSS confirmation: within 10 bars after the sweep, a candle closes beyond that structure level.
- Entry: next M1 bar open after MSS; long at Ask Open, short at Bid Open.
- Stop: beyond the sweep extreme by 0.25 × ATR(14).
- Valid risk: 0.5–2.0 × ATR(14).
- Target: 2R; one open position maximum.
- Long exits use Bid; short exits use Ask.
- If stop and target both touch in one M1 bar, SL is assumed first. Gap-through exits fill at the opening executable quote.
- Sweep lookback cannot cross a missing M1 minute; pending sweep/MSS candidates are invalidated across session gaps.
- No slippage, commissions, swap/rollover, session/time filter, HTF bias, news filter, or position sizing model.

## Results — exploratory one-month sample

| Metric | Result |
|---|---:|
| Trades | 4 |
| Wins / losses | 2 / 2 |
| Win rate | 50.0% |
| Net PnL | **+26.0775 price units** |
| Profit factor | 2.6150 |
| Expectancy | +0.5000R / trade |
| Total R | +2.0000R |
| Maximum realized-equity drawdown | 8.7348 price units |
| Long / short trades | 1 / 3 |
| TP / SL exits | 2 / 2 |
| Gap exits | 0 |

## Interpretation

The observed result is positive, but **four trades are far too few to establish an edge**. It is highly sensitive to individual outcomes and should be treated as an initial rule/pipeline check, not a profitable strategy claim. No parameter tuning was performed against this month.

This is a micro-MSS proxy, not a full discretionary ICT interpretation: the structure break is a close beyond a fixed prior five-bar extreme. The next research iteration should add more history and test the rule unchanged before exploring any variations.

## Engineering verification

The shared regression suite passed **95/95 tests on Python 3.11 and 95/95 on Python 3.12** in [run #229](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48174198338). It includes sweep/MSS confirmation timing, no-lookahead entry, one-position constraint, and missing-minute invalidation.
