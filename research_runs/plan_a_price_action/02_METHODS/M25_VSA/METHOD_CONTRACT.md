# M25 — Tom Williams-Style Volume Spread Analysis (adjacent framework)

## Classification
M25 is an adjacent volume-price framework, not a pure OHLC price-action school. It is tested separately because it uses spread/range, close location and broker tick activity. It does not claim to reproduce full discretionary VSA.

## Frozen setup families
- No Demand: preceding up bar, spread <=0.8 ATR, tick volume <=0.70 of prior 20-bar median, close location <=0.70, after short uptrend; confirm short only when next completed M5 bar closes below setup-bar low.
- No Supply: mirrored down bar, narrow spread, low tick activity, after short downtrend; confirm long on next M5 close above setup-bar high.
- Stopping Volume: preceding down bar spread >=1.2 ATR, relative tick activity >=1.8, close in upper 40%, at prior 20-bar low; confirm long on next M5 close above setup-bar high.
- Buying Climax: mirrored up bar with high tick activity and close in lower 40% near prior 20-bar high; confirm short on next M5 close below setup-bar low.
- Upthrust: setup bar trades above prior 20-bar high, closes back below it with relative tick activity >=1.5 and close in lower 35%; confirm short next bar below setup-bar low.
- Spring: setup bar trades below prior 20-bar low, closes back above it with relative tick activity >=1.5 and close in upper 35%; confirm long next bar above setup-bar high.
- Tick activity baseline: rolling median of prior 20 M5 bars; no use of current bar in baseline.
- Instrument/source: LiteFinance XAUUSD_l M1 BID with broker `tick_volume`; M5 signal / M1 execution; DEV 2016–2022, VAL 2023–2024; lockbox 2025+ untouched.
- Stop: last confirmed M5 swing; reject 0.5–2.0 ATR; 1R/2R/3R targets; risk 0.5%; max 2 trades/day; daily stop -2R; London 02–05 ET / NY AM 07–10 ET; flatten 16:00 ET; stop-first.

## Critical volume semantics
The source archive contains `tick_volume` in all 188 months, but this is broker-feed quote/tick activity, not centralized gold traded volume. The `real_volume` field is excluded pending semantic validation. VSA signals must not be described as exchange-volume or consolidated order-flow evidence.

## Limitations
BID-only zero-spread proxy; no Ask verification, calibrated execution costs, news exclusions or lockbox. VSA is adjacent to price action and correlated with M10 VPA, M06 Wyckoff and M11 TPO; include it in global multiple-testing correction.
