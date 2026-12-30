# PA-M15-EXP0002 — Naked Forex Belt gap-reversal setup

Status: preregistered; execution pending.

## Objective
Test the seventh Naked Forex named setup, Belt, separately from the six other setups tested in PA-M15-EXP0001.

## Frozen operational definition
- Timeframe: completed H1 bars, M1 execution.
- Gap: current H1 open differs from prior H1 close by at least 0.5 × ATR(14).
- Bullish Belt: gap down, current H1 candle closes above its open and in the upper 30% of its range, and its low is within 0.25 ATR of the last confirmed H1 swing low.
- Bearish Belt: gap up, current H1 candle closes below its open and in the lower 30% of its range, and its high is within 0.25 ATR of the last confirmed H1 swing high.
- Signal is known only after the H1 bar closes; entry is next observed M1 open.
- Stop is beyond the Belt candle extreme, and risk must be 0.5–2 ATR.
- 1R/2R/3R targets are separate hypotheses.

## Execution and controls
- LiteFinance XAUUSD_l M1 BID archive, SHA-256 adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- DEV 2016–2022, VAL 2023–2024; 2025+ lockbox excluded.
- Plan A 0.5% risk, max two trades per New York day, daily stop -2R, London 02–05 ET / NY AM 07–10 ET, 16:00 ET exit, stop-first.
- BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusion.

## Acceptance
Three family/target hypotheses; under-300 DEV samples are exploratory only and receive p=1 before Holm. No approval without the global Plan A statistical gates and later lockbox validation.
