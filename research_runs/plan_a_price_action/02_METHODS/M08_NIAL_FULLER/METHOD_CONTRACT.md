# M08 — Nial Fuller-Style Pin Bar / Fakey Contract v0.1

Frozen proxies:
- Pin bar: range at least 0.8 ATR; rejection wick at least 2x body; opposite wick at most 0.75x body; close in outer 30 percent of candle range.
- Fakey: bar i-2 is mother bar; bar i-1 is strictly inside; current bar sweeps one mother-bar edge and closes back inside in reversal direction.

Engulfing is tracked under the separate classical candle method to avoid silent double counting. These rules do not reproduce all discretionary context or trade management.
