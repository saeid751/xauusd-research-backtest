# XAUUSD full-history EMA baseline — 2026-12-12

## Execution provenance
- Kaggle kernel: `kbpl751/xauusd-full-history-corrected-backtest-2003-2026`
- Result status: `COMPLETED_R_MULTIPLE_BASELINE_WITH_GAPS_QUARANTINED`
- Range: 2003-05-05 00:01 UTC through 2026-11-30 (exclusive end 2026-12-01), 283 calendar months.
- Strategy: EMA diagnostic baseline, 15-minute signal timeframe.
- Result artifact size: 320,837 bytes.
- Result artifact SHA-256: `5aee6a891b3bdf279a280df90341c04d11e1593b5dac84a3328bb6f7782c62de`.
- Gap handling: gaps were quarantined; no missing candles were forward-filled or synthesized.

## Primary results

| Scenario | Trades | Expectancy (R/trade) | Profit factor | Net R | Max drawdown (R) | Win rate |
|---|---:|---:|---:|---:|---:|---:|
| Zero-spread, all events, base | 3,109 | -0.02805 | 0.95704 | -87.21 | -150.79 | 33.74% |
| Source Bid/Ask, all events, base | 3,152 | -0.20960 | 0.70830 | -660.67 | -681.67 | 27.47% |

## Zero-spread slippage stress

| Slippage (R) | Trades | Expectancy (R/trade) | Profit factor | Net R |
|---:|---:|---:|---:|---:|
| 0.05 | 3,118 | -0.07695 | 0.88603 | -239.92 |
| 0.10 | 3,122 | -0.12776 | 0.81721 | -398.88 |
| 0.15 | 3,126 | -0.18040 | 0.75086 | -563.93 |
| 0.20 | 3,129 | -0.21650 | 0.70876 | -677.43 |

Additional diagnostics:
- Zero-spread, explicit events only, 15m, 0.10 slippage: expectancy -0.12776R, PF 0.81721, net -398.88R.
- Zero-spread, all events, 30m, 0.10 slippage: expectancy -0.13106R, PF 0.81303, net -404.06R.
- The zero-spread base scenario had 2 gap-exposed trades touching 247 quarantined missing minutes. The source Bid/Ask base scenario had 1 gap-exposed trade touching 67 quarantined missing minutes. These exposures remain flagged; they are not repaired by synthetic data.

## Interpretation and decision
This EMA baseline is **not profitable** on the full-history sample, even under the user's zero-spread assumption. Bid/Ask execution-side pricing and slippage stress make the result materially worse. It must not be promoted as a trading strategy.

This does **not** reject ICT or other price-action hypotheses. Those require separate, pre-registered rules and independent OOS testing. The baseline is a diagnostic reference only.

This report does not certify the full multi-timeframe archive. The separate 10-year/21-month Kaggle pipeline is still being revalidated after a manifest serialization correction; its final completion status and all-timeframe manifest remain required gates.
