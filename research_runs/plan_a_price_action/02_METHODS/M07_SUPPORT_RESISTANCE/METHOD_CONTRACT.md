# M07 — Support / Resistance Break-and-Retest Contract v0.1

Frozen proxy:
- Support/resistance are prior rolling 20-bar low/high, excluding current bar.
- Breakout requires a close beyond the relevant level in candle direction.
- Retest must occur within five subsequent observed bars.
- Bull retest reaches within 0.15 ATR above broken resistance and closes back above it with a bullish candle.
- Bear retest reaches within 0.15 ATR below broken support and closes back below it with a bearish candle.

Levels are mechanical rolling extrema, not discretionary zones. Breakout and retest remain distinct from plain market-structure break.
