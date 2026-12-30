# M05 — ICT / SMC Price-Action Proxies Contract v0.1

Separate hypotheses:
- Liquidity sweep reversal: breach prior rolling 20-bar high/low and close back inside.
- Geometric FVG: three-bar gap.
- Displacement FVG: three-bar gap plus middle-candle body at least the ATR known before that candle.
- Order-block retest: displacement beyond prior 20-bar extreme, body at least 1.5 pre-event ATR; zone is last opposite candle in prior five bars; first later retest within 20 bars that closes beyond the zone in displacement direction.
- CHoCH proxy: break of prior 20-bar extreme against EMA20/EMA50 state.

These proxies omit parts of the full ICT/SMC framework such as dealing-range narrative, premium/discount, inducement and discretionary higher-timeframe context. Keep each output family separate.
