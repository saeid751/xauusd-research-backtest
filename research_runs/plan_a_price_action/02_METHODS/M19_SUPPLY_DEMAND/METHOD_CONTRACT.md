# M19 — Classical Supply/Demand Zones (base, departure, first retest)

## Frozen operational proxy
- Source: LiteFinance XAUUSD_l M1; H1 signals, M1 execution.
- Base: longest qualifying 1–3 completed H1 bars immediately preceding a departure; mean bar range <=0.8 ATR(14) and total base range <=1.5 ATR.
- Departure: within the next three H1 bars, true range >=1.5 ATR and close in the top/bottom 20% of the bar, beyond the base extreme.
- Demand zone: base low to highest base open/close. Supply zone: lowest base open/close to base high.
- Freshness: monitor the first retest only, for at most 20 H1 bars after departure. Demand first touch must reject and close back above proximal boundary without breaking distal low; supply is mirrored. A failed first touch consumes/invalidates the zone; later retests are not counted.
- Entry: next M1 open after completed H1 rejection bar (confirmed-retest variant, not a resting limit order).
- Stop: 0.1 H1 ATR beyond distal zone boundary; reject risk outside 0.5–2 ATR.
- Separate demand and supply families; TP 1R/2R/3R.
- 0.5% risk, max two trades/day, daily stop -2R, London 02–05 ET / NY AM 07–10 ET, 16:00 ET exit, stop-first.
- DEV 2016–2022, VAL 2023–2024; 2025+ lockbox untouched.

This is a deterministic base/departure/fresh-first-retest proxy, not a complete discretionary Sam Seiden-style supply/demand reproduction. It differs from ICT/SMC order-block/FVG/liquidity hypotheses by using only base geometry, impulse departure and first retest.
