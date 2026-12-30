# PA-M15-EXP0003 — Naked Forex M5 signal variant

- Source: LiteFinance XAUUSD_l M1 archive, SHA-256 adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- M5 signals / M1 BID execution; DEV 2016–2022, VAL 2023–2024; lockbox untouched.
- Six separately registered patterns: Last Kiss, Big Shadow, Wammies/Moolahs, Kangaroo Tail, Big Belt and Trendy Kangaroo; 6 × 3 targets = 18 hypotheses.
- Frozen catalyst/zone definitions in `scripts/path_a/run_m13_naked_forex.py`; no tuning on VAL.
- 0.5% risk; last confirmed M5 swing stop; 0.5–2 ATR eligibility; 1R/2R/3R.
- Plan A sessions, max 2 trades/day, daily stop -2R, 16:00 ET exit; stop-first.
- BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusion.
- This is a separate timeframe/contract experiment from M15 EXP0001 H1 patterns and EXP0002 Big Belt; all trials remain in the multiple-testing universe.
