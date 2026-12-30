# M24 — Trendline Bounce and Break/Retest Price Action

## Scope
Tests two distinct diagonal-level price-action families: trendline bounce continuation and break/retest reversal. Horizontal support/resistance remains M07; classic converging patterns remain M20.

## Frozen rules
- Instrument/source: LiteFinance XAUUSD_l M1 BID; M5 signal; next-observed M1 execution.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox untouched.
- Trendline construction: least-squares line through the latest three confirmed swing lows (support) or highs (resistance), left/right pivot confirmation=2; pivot data only becomes available after confirmation; discard pivots older than 100 M5 bars.
- Valid rising support: three swing lows, positive slope between 0.01 and 0.25 ATR per bar, maximum pivot-to-line residual <=0.35 ATR. Valid falling resistance is mirrored.
- Bounce: price tests line within 0.25 ATR and completed M5 candle closes back on trend side with matching candle direction.
- Break: completed M5 close crosses line by at least 0.10 ATR.
- Retest: within next 10 M5 bars, price revisits within 0.25 ATR of frozen broken line and closes at least 0.10 ATR back on the breakout side; signal only after that close.
- Stop: latest confirmed opposing swing for bounce; retest candle extreme for break/retest; reject 0.5–2.0 ATR. Targets 1R/2R/3R; risk 0.5%; max 2 trades/day; daily stop -2R; London 02–05 ET / NY AM 07–10 ET; flatten 16:00 ET; stop-first.

## Limitations
Mechanical trendline fitting is a proxy for discretionary line drawing; no human chart interpretation. Lines are frozen from confirmed pivots and thresholds, not selected after seeing the result. BID-only zero-spread proxy; no Ask verification, calibrated costs, news exclusions or lockbox. Trendline families overlap with M07/M20 and require global correction.

## Sources
- BabyPips, trendline rules: at least two pivots to draw and three to confirm; bounce, break/retest and channel are separate use cases: https://www.babypips.com/learn/forex/trend-lines
- Wiley, *The Forex Trading Course*, “Mapping Price Action”: trend lines and three-line break charts in FX price analysis: https://onlinelibrary.wiley.com/doi/10.1002/9781119002765.ch10
