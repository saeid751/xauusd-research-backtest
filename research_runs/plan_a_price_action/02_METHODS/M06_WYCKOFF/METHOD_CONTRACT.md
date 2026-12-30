# M06 — Wyckoff Spring / Upthrust Proxy Contract v0.1

Frozen proxy:
- Prior range is the rolling 20-bar high/low, excluding current bar.
- Directional efficiency is absolute net 20-bar close change divided by the sum of absolute close changes.
- Spring: current low breaches prior range low, close reclaims above it, and efficiency is below 0.25.
- Upthrust: current high breaches prior range high, close falls back below it, and efficiency is below 0.25.

Volume/effort-result confirmation is not included. This is not a complete Wyckoff campaign analysis; do not infer volume or composite-operator activity from OHLC.
