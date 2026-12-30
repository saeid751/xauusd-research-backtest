# PA-M15-EXP0002 — Naked Forex Belt gap-reversal setup

Status: COMPLETED_PROVISIONAL — 2 signals, 0 fills; insufficient sample; NOT_APPROVED.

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


## Execution result (2026-12-31)
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52847129043 (success).
- Artifact: `18278774900`; artifact SHA-256 `470771da97aaa89907b3bf607953d7b9dd3948a07685cf30d3116c448d894b80`.
- Source archive SHA-256 verified; 108 months / 3,211,071 unique rows; 11 identical cross-month copies removed; zero conflicting duplicates.
- Two qualifying signals across the full DEV+VAL period, zero executed trades across 1R/2R/3R variants. Zero execution QA violations because no fills occurred.
- Under-300-trade inference correctly marks all three variants exploratory; 0 simple flags, 0 Holm-significant. Robustness and nested walk-forward are not estimable with zero trades.
- A prior run failed only because the statistics utility attempted to parse the zero-byte trades file. The parser now treats a zero-trade CSV as a valid empty result; regression tests passed in the successful rerun.
- Verdict: insufficient sample / NOT_APPROVED. This is not evidence that the Belt concept has negative expectancy; it is evidence that the frozen rule generated too few trades on this instrument and period.
