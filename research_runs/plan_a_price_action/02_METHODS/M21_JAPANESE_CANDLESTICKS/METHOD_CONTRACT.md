# M21 — Japanese Candlestick Price Action (Nison-style rule families)

## Scope and separation
M21 tests canonical Japanese reversal formations as separate executable hypotheses. Existing engulfing/inside-bar families in M02, pin/fakey patterns in M08 and James16 setups in M16 are not repeated. M21 covers hammer/shooting star, morning/evening star, bullish/bearish harami, piercing line and dark-cloud cover.

## Frozen operational rules
- Instrument: LiteFinance MT5 XAUUSD_l, M1 BID source; M5 signal bars and next-observed M1 execution.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox untouched.
- Hammer: lower shadow >=2x real body; upper shadow <=0.5x body; body <=35% of range; close in upper 35%; at prior 20-bar support and after a short downtrend.
- Shooting star: mirrored upper-shadow rule at prior 20-bar resistance after short uptrend.
- Morning/evening star: large first trend candle (body >=0.6 ATR), small middle candle (body <=35% of its range), decisive opposite third candle (body >=0.5 ATR) closing beyond midpoint of first body; support/resistance location required.
- Harami: current real body fully contained within prior large real body (prior body >=0.6 ATR), current body <=50% of prior body, opposite candle colour and support/resistance location.
- Piercing line/dark-cloud cover: prior large trend body >=0.6 ATR; second candle gaps beyond prior close and closes through midpoint but not through prior open; support/resistance location required.
- All patterns confirmed only on completed M5 close; no forward data. Stop: last confirmed M5 swing, reject 0.5–2 ATR; 1R/2R/3R targets; risk 0.5%; max 2 trades/day; daily stop -2R; London 02–05 ET / NY AM 07–10 ET; flatten 16:00 ET; stop-first.

## Limitations
Mechanical candle geometry and location filters are proxies, not discretionary candlestick interpretation. Candlestick families overlap statistically and are correlated with other PA patterns; global family-wise correction is required. BID-only zero-spread proxy; no Ask verification, calibrated costs, news exclusion or lockbox test.

## Taxonomy source
Wiley, *Essentials of Technical Analysis for Financial Markets*, Chapter 8, treats Japanese candlestick formations separately from Western chart patterns and discusses single- and multi-candle structures: https://onlinelibrary.wiley.com/doi/10.1002/9781119204213.ch8
