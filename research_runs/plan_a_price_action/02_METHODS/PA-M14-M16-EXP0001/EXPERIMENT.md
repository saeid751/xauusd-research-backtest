# PA-M14-M16-EXP0001 — Joe Ross, Naked Forex and James16

- Data: LiteFinance XAUUSD_l M1 BID archive, SHA-256 adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- Signal timeframe: completed H1; execution: M1 BID, zero-spread proxy.
- Families: 2 Joe Ross + 6 Naked Forex + 4 James16 = 12 independently registered entry families.
- Targets: 1R, 2R, 3R.
- Splits: DEV 2016–2022, VAL 2023–2024. Lockbox 2025+ untouched.
- Risk/session/daily controls: Plan A defaults (0.5% risk, max 2 trades/day, daily stop -2R, London 02–05 ET and NY AM 07–10 ET, time exit 16:00 ET, structural stop 0.5–2 ATR).
- Signal confirmation: only confirmed two-left/two-right pivots and completed H1 bars; no lookahead.
- Method fidelity: all 12 are deterministic OHLC proxies; discretionary context, trendline drawing and trader judgment are not fully represented.
- No Fibonacci/harmonic/Elliott rules.
- Statistical review: moving-block bootstrap, Holm, Romano-Wolf, approximate DSR, CSCV PBO and five rolling-origin folds.
- No deployment approval without independent Ask/cost validation, nested parameter-level WF and lockbox.
