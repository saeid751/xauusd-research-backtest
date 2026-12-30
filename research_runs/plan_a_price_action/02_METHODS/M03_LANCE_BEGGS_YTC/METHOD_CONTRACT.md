# M03 — Lance Beggs / YTC Trend-Pullback Contract v0.1

Frozen proxy:
- Bull context: EMA20 above EMA50 and close above EMA50; bear context is inverse.
- A pullback test occurs when one of the most recent four bars touches EMA20 and closes on the trend side.
- Trigger: bullish close above prior high in bull context; bearish close below prior low in bear context.

This is a mechanical trend-pullback proxy, not full YTC market-state, trade-location and discretionary trigger analysis. Signal close and next-observed-bar entry are causal. Keep separate from Brooks.
