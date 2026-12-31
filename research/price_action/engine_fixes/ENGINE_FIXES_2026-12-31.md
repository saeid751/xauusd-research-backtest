# Engine Fixes — HSSD Setup Discovery Failure Mission

Date: 2026-12-31

## Defects found (see diagnostics/ENGINE_AUDIT_2026-12-31.md)

1. BID-only execution (no Ask/spread/slippage/commission) — documented, not fixed.
2. No news calendar (NFP/CPI/FOMC +/-15m) — documented, not fixed.
3. Discovery rules too permissive (no effect-size or multiple-testing gate) — documented.
4. Deprecation warning in resample() (NumPy generic timedelta unit) — minor, noted.

## Fixes applied in this session

- None to engine code. All 203 tests pass; no defect reproduced by a failing test.
- Data restored and converted (2016-2024, Bid + Ask, separate, no forward-fill).
- Hypothesis screen re-run on full 2016-2024 data (3.95M rows).

## Recommended next fixes (not applied)

1. Integrate Ask-side fills and spread/slippage/commission into portfolio_simulator.
2. Add news calendar exclusion (+/-15m around NFP/CPI/FOMC).
3. Add effect-size and multiple-testing gates to discovery (DSR/PBO/WFE on candidates).
4. Run per-method portfolio backtests (M01-M25) with structural SL/TP.
5. Run walk-forward and lockbox evaluation on frozen method only.
