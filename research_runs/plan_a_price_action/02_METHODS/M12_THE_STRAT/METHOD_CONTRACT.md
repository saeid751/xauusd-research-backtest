# M12 — The Strat Price-Action Contract v0.1

Status: included in the next 23-family batch as OHLC bar-sequence proxies.

## Source and scope
The Strat classifies each candle relative to the immediately preceding candle and combines those bar scenarios with timeframe continuity and broadening formations. Sources:
- https://www.thestrat-indicators.com/about
- https://alaricsecurities.com/downloads/Alaric_Secuties_The_Strat_Fundamentals_%20Practical_Guide.pdf

The current proxies test bar sequences only. They do not reproduce the full multi-timeframe continuity or discretionary broadening-formation analysis.

## Frozen bar types
- Type 1: current high <= prior high AND current low >= prior low.
- Type 2U: current high > prior high AND current low >= prior low.
- Type 2D: current low < prior low AND current high <= prior high.
- Type 3: current high > prior high AND current low < prior low.
- Ties are treated as not broken.

## Frozen pattern families
- 2-1-2 continuation: 2U-1-2U long or 2D-1-2D short.
- 2-1-2 reversal: 2D-1-2U long or 2U-1-2D short.
- 3-1-2: 3-1-2U long or 3-1-2D short.
- 1-2-2 RevStrat proxy: 1-2D-2U long or 1-2U-2D short.

Each pattern is confirmed only after the final bar closes. The event screen enters on the next observed bar; the common portfolio screen uses M5 signal and next-observed M1 entry, confirmed M5 swing stop, 0.5–2 ATR eligibility and shared Plan A risk limits.

## Limitations
The proxy does not apply full timeframe continuity, broadening formations, lower-timeframe trigger/stop selection, native breakout-at-trigger-bar entry, The Strat-specific stop placement or all discretionary setup filters. It waits for the pattern bar to close and uses the shared confirmed M5 swing stop plus next-observed M1 entry; this is intentionally comparable with other Plan A methods but differs from native The Strat execution. Results must be labelled The Strat bar-sequence proxies, not full The Strat method performance.
