# Plan A — DEV-only Robustness Diagnostics

- Candidate universe: 90 family/target variants; DEV 2016–2022 only.
- Romano–Wolf stepdown: 2,000 common circular moving-block resamples with 5-business-day blocks; identical sampled date blocks preserve cross-candidate dependence.
- CSCV PBO: 252 valid 5-of-10 contiguous-block combinations; minimum 100 in-sample and 50 out-of-sample trades.
- DSR: approximation based on daily aggregate R returns, sample skew/kurtosis and 90 candidate trials; not a broker-net equity Sharpe.
- VAL 2023–2024 and 2025+ lockbox were excluded.
- Inputs were the already-downloaded 23-family and corrected Brooks trade artifacts; no raw archive was downloaded again. The reproducible script is `scripts/path_a/run_pa_robustness_diagnostics.py`; unit tests and compilation passed.

## Romano–Wolf stepdown survivors

| Family | TP | DEV n | DEV mean R | Stepdown p |
|---|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3186 | +0.136 | 0.001499 |
| ytc_trend_pullback | 2R | 3219 | +0.093 | 0.008496 |

## Highest DSR estimates

| Family | TP | Daily Sharpe (unannualized) | DSR |
|---|---:|---:|---:|
| ytc_trend_pullback | 3R | 0.1002 | 0.9737 |
| ytc_trend_pullback | 2R | 0.0868 | 0.8991 |
| mack_second_entry_proxy | 3R | 0.0715 | 0.7393 |
| mack_second_entry_proxy | 2R | 0.0599 | 0.5383 |
| ytc_trend_pullback | 1R | 0.0604 | 0.5320 |
| trend_pullback | 3R | 0.0473 | 0.3301 |
| brooks_h1_h2 | 3R | 0.0457 | 0.3227 |
| mack_second_entry_proxy | 1R | 0.0464 | 0.3033 |
| ict_displacement_fvg | 3R | 0.0359 | 0.1761 |
| double_top_bottom | 2R | 0.0347 | 0.1653 |

## CSCV Probability of Backtest Overfitting

- PBO = **0.3373** across 252 valid combinations.
- PBO is the fraction of combinations where the in-sample winner ranks below the median among candidates in the complementary out-of-sample blocks.
- Most frequently selected in-sample winners: double_top_bottom (84), ytc_trend_pullback (67), brooks_h1_h2 (49), brooks_l1_l2 (18), smc_choch_proxy (10), trend_breakout (10).

## Interpretation

YTC 2R and 3R also survive the first-pass Romano–Wolf stepdown. YTC 3R has an approximate daily-R DSR of 0.9737, while YTC 2R is 0.8991. The CSCV PBO estimate is 0.3373, indicating non-trivial but not majority overfitting risk under this fixed 90-candidate universe.

These diagnostics do not overturn the holdout and execution-cost findings: both YTC candidates have weak VAL gross expectancy and become negative under the 0.05R stress; the separate 26-point XAUUSD_l snapshot scenario is substantially more punitive. No candidate is approved as profitable.

Limitations: PBO/DSR operate on the tested fixed family/target universe and daily R proxy, not all discretionary or external parameter searches. This does not replace calibrated Ask/Bid execution, commission/slippage, scheduled-news exclusions, full parameter-level nested walk-forward or untouched lockbox validation.
