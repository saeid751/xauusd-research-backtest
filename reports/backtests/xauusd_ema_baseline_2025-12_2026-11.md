# XAUUSD one-year baseline backtest — 2025-12 to 2026-11

**Status:** COMPLETED — baseline is negative; do not promote as a trading strategy.

- Dataset Release: `xauusd-year-2025-12_2026-12-v1`
- Range: 2025-12-01 inclusive to 2026-12-01 exclusive.
- Input: 355,549 session M1 bars per side, Bid/Ask aligned.
- Strategy: M15 EMA20/EMA50 crossover; ATR14 stop 1.5x; target 2R.
- Execution: next M1 open; long Ask entry/Bid exit, short Bid entry/Ask exit; stop-first if both stop and target touch in one M1 bar.
- Filters: New York local London/NY killzones, at most two entries per NY day, one concurrent position.
- Spread is incorporated through Bid/Ask fills and is not subtracted a second time.

| Scenario | Trades | Win rate | Expectancy (R) | Profit factor | Net R | Max drawdown (R) |
|---|---:|---:|---:|---:|---:|---:|
| Base | 110 | 26.36% | -0.2091 | 0.716 | -23.00 | -38.00 |
| Slippage 0.05 | 110 | 26.36% | -0.2143 | 0.710 | -23.57 | -38.37 |
| Slippage 0.10 | 110 | 25.45% | -0.2468 | 0.672 | -27.14 | -40.82 |

**Interpretation:** the tested EMA baseline has negative expectancy and PF below 1 in all three scenarios. It fails the project's edge criteria. Preserve this negative result as a baseline rejection; do not optimize parameters on this same one-year sample and present it as OOS evidence.

**Limitations:** one-year sample only; no economic-news blackout, commissions, or calibrated broker-specific slippage; EMA crossover is a comparator, not an ICT setup. Further validation must use the pre-registered Dev/Validation/Lockbox splits and cost stress.
 
Machine-readable metrics: `xauusd_ema_baseline_2025-12_2026-11.json`.
Trade ledger: attached to GitHub Actions run 48330445266 as artifact `xauusd-one-year-baseline-backtest` (110 trades; artifact expires 2027-01-08).
