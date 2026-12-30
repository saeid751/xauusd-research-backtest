# Plan A hypothesis contracts — version 2

All signals are evaluated only after the current bar closes. Execution for event studies is the next observed bar Open. For each event, forward returns exit at the Close of the 5th, 10th, or 20th observed bar after entry. Entry and exit must both remain inside the same split. The first-pass event study is not a portfolio backtest.

## Shared inputs
- OHLC bars derived from LiteFinance XAUUSD_l BID M1 data.
- Timeframes: M1, M5, M15, H1.
- True Range: max(High-Low, abs(High-prev Close), abs(Low-prev Close)).
- ATR: EWM with alpha=1/14 and min_periods=14.
- Prior 20-bar High/Low excludes the current bar.
- EMA20/EMA50 use adjust=False and their stated min periods.
- No forward fill or synthetic bars.

## Signal families

1. **Market-structure break**
   - Long: Close > prior 20-bar maximum High.
   - Short: Close < prior 20-bar minimum Low.

2. **Liquidity-sweep reversal**
   - Long: Low < prior 20-bar minimum Low and Close > that prior Low.
   - Short: High > prior 20-bar maximum High and Close < that prior High.

3. **Trend pullback**
   - Long: Close > EMA50, Low <= EMA20, and Close > EMA20.
   - Short: Close < EMA50, High >= EMA20, and Close < EMA20.

4. **Mean reversion Z=2**
   - Z score uses rolling 20-bar Close mean and population standard deviation.
   - Long: Z <= -2. Short: Z >= +2.

5. **Three-candle FVG continuation**
   - Long: current Low > High two bars earlier.
   - Short: current High < Low two bars earlier.
   - This is a deliberately simple geometric gap definition; it is not a full ICT/SMC displacement, mitigation, or context contract.

6. **Volatility expansion**
   - Long: True Range > 1.5 ATR and Close > Open.
   - Short: True Range > 1.5 ATR and Close < Open.

7. **Engulfing reversal**
   - Long: current bullish body fully engulfs the preceding bearish body.
   - Short: current bearish body fully engulfs the preceding bullish body.
   - Wicks are not required to engulf.

8. **Inside-bar breakout**
   - The immediately preceding bar must be inside the bar two positions earlier (strictly lower High and higher Low).
   - Long: current Close > the mother bar High.
   - Short: current Close < the mother bar Low.

9. **Order Block retest**
   - Bullish displacement: current Close > prior 20-bar High, bullish body, and body size >=1.5 times the ATR known at the prior bar close (ATR shifted one bar).
   - Bearish displacement: current Close < prior 20-bar Low, bearish body, and body size >=1.5 times the prior-bar ATR.
   - The zone is the full High-Low range of the last opposite-colour candle in the five bars before displacement.
   - The zone is active only after the displacement bar and expires after 20 subsequent bars.
   - A long signal requires a later bar to intersect the zone, close above its High, and be bullish.
   - A short signal requires a later bar to intersect the zone, close below its Low, and be bearish.
   - Only the first successful retest of a zone can signal. No signal is emitted on the displacement bar itself. If opposing zones trigger simultaneously, the bar is rejected (no directional signal).

## Session-conditioned analysis
- Session is assigned using the next observed bar's entry timestamp, converted from UTC to `America/New_York` with DST-aware timezone rules.
- LONDON: 02:00 inclusive to 05:00 exclusive New York local time.
- NY_AM: 07:00 inclusive to 10:00 exclusive New York local time.
- OTHER: all remaining entry timestamps.
- Session-conditioned metrics are reported separately and do not alter the DEV-only global candidate flags.

## Split and inference controls
- DEV: 2016-01-01 inclusive to 2023-01-01 exclusive.
- VAL: 2023-01-01 inclusive to 2025-01-01 exclusive.
- Every event's next-bar entry and horizon exit must lie inside its own split.
- DEV-only means determine candidate flags. VAL is descriptive holdout only; it must not tune definitions or select candidates.
- Events overlap and are not independent. Event counts and raw means do not establish statistical significance.
- These contracts still lack ASK-side execution, costs, SL/TP path simulation, portfolio constraints, overlap-aware inference, multiple-testing correction and lockbox validation.
