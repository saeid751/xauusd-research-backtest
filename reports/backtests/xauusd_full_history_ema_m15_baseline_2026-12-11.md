# XAUUSD full-history baseline results — 2026-12-11

## Execution status

A Kaggle CPU notebook run completed with the marker `XAUUSD_FULL_HISTORY_BASELINE: PASS`. The notebook was private, used the already-mounted dataset `kbpl751/xauusd-historical-archive-20261210`, and did not upload or redownload the source archive during this run.

- Kaggle notebook: `kbpl751/xauusd-full-history-ema-baseline`
- Kaggle kernel ID: `151352127`
- Dataset: `kbpl751/xauusd-historical-archive-20261210`
- Range: 2003-05 through 2026-11 (283 calendar months)
- First source timestamp: 2003-05-05 00:01 UTC
- Last source timestamp: 2026-11-30 23:59 UTC
- Raw M1 rows: 10,364,649 per side (Bid and Ask)
- Session-filtered M1 rows: 8,377,772 per side
- Common Bid/Ask timestamps after filtering: 8,377,772
- Complete M15 bars: 557,972
- Non-zero EMA crossover signals: 10,677
- Missing expected-open M1 minutes under the calendar model: 11,149
- Modeled expected-open minutes: 8,388,921
- Coverage ratio under that calendar model: 99.8671%

The 11,149-minute discrepancy is not automatically classified as source corruption: some historical closures may be absent from the proxy calendar. No synthetic candles were inserted. Eleven trades in the base run crossed one or more flagged expected-open gaps; gap-free metrics are reported separately.

## Strategy tested

This is a simple comparator, not an ICT strategy:

- M15 EMA20/EMA50 crossover
- ATR14
- Stop distance: 1.5 ATR
- Target: 2R
- Next available M1 open for execution
- Long: Ask entry / Bid exit; short: Bid entry / Ask exit
- SL-first when stop and target are both touched within the same bar
- One open position; maximum two entries per New York day
- Nominal risk 0.5%; results expressed in R without compounding
- Modeled XAUUSD session and London/NY killzone filters

## Results

| Slippage scenario | Trades | Win rate | Expectancy (R/trade) | Profit factor | Net R |
|---|---:|---:|---:|---:|---:|
| Base (0.00 price units) | 3,237 | 24.03% | -0.2790 | 0.633 | -903.0 |
| 0.05 | 3,237 | 23.05% | -0.3383 | 0.573 | -1,095.0 |
| 0.10 | 3,238 | 22.08% | -0.3969 | 0.520 | -1,285.0 |
| 0.15 (1.5x stress) | 3,239 | 21.24% | -0.4517 | 0.475 | -1,463.2 |
| 0.20 (2x stress) | 3,243 | 20.23% | -0.5119 | 0.429 | -1,659.9 |

Base gap-free subset: 3,226 trades, expectancy -0.2821R, profit factor 0.629, net -910R. The result remains strongly negative after excluding trades exposed to the flagged expected-open gaps.

## Interpretation

The tested EMA crossover is not profitable over this full-history in-sample sample, even before additional slippage stress. It is a useful negative baseline and should not be promoted as a candidate edge. This does not establish that ICT or other price-action setups are unprofitable; they have not been tested by this run.

## Limitations

- Full-history in-sample result only; no independent OOS/holdout claim.
- This is not an ICT strategy.
- The historical session calendar is partly proxy-based; 11,149 expected-open minutes are absent or fall in unmodeled historical closures.
- No economic-news blackout, 16:00 ET forced flatten, or daily -2R stop was included in this baseline.
- Gap-through execution and broker-specific LiteFinance slippage/commission calibration are not modeled.
- Bid/Ask are from the Dukascopy source feed. Its spread statistics must not be represented as LiteFinance broker spread.
- The baseline report and trade ledger were written to the Kaggle kernel working directory. They have not yet been exported as durable GitHub/Kaggle dataset artifacts in this commit.

## Next research stage

Do not optimize the EMA comparator. Proceed to pre-registered, rule-based ICT/price-action families (liquidity sweep, displacement/MSS, FVG, order block) with explicit event and confirmation timestamps, non-lookahead execution, and identical cost/risk conventions. Run components individually before fixed combinations; preserve all negative results and avoid selecting parameters on the same full-history sample as proof of edge.


## Post-run code audit — 2026-12-11

**Status: PROVISIONAL / NOT A VALIDATED BENCHMARK.** A later source review found two execution/indicator defects in the notebook implementation used for the metrics above:

1. M15 high/low were derived from the resampled M1 close series rather than the underlying M1 high/low extremes, distorting ATR and therefore stop distances.
2. A stop crossed by an adverse opening gap was filled at the stop level rather than the worse executable Bid/Ask open, overstating performance.

The corrected implementation is in branch `fix/backtest-engine-qa-2026-12-11`; its seven synthetic regression tests pass. The full-history Kaggle comparator must be rerun with this corrected engine before any of the metrics above are used for strategy comparison. The prior numbers remain here only as an immutable record of the superseded run.

The 0.5% parameter is a nominal research assumption only; the engine does not calculate contract quantity or account-equity returns. The corrected engine supports the 16:00 ET flatten and -2R daily realized-loss cutoff, and the research baseline runners now enable both.
