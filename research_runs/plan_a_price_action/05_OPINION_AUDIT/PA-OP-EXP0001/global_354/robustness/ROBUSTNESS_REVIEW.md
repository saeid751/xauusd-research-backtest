# Plan A — DEV-only Robustness Diagnostics

- Active return-matrix candidates: 339 family/target variants; DEV 2016–2022 only.
- DSR multiple-testing trial count: 354 registered hypotheses (includes zero-trade hypotheses absent from the return matrix).
- Inferential eligibility: minimum 300 DEV trades for Romano–Wolf and DSR; lower-sample variants are retained descriptively but cannot be inferential survivors.
- Romano–Wolf: 2000 common circular moving-block resamples, 5 business-day blocks; same sampled date blocks preserve cross-candidate dependence.
- Romano–Wolf stepdown p<0.05: 2 candidates.
- CSCV PBO: 0.2698 across 252 valid 5-of-10 block combinations; in-sample minimum 100 trades and OOS minimum 50.
- DSR is an approximation using daily aggregate R returns, the registered trial count and sample skew/kurtosis; it is not a broker-net equity Sharpe.
- PBO measures family/target selection overfitting among the tested fixed candidates; it does not account for undocumented parameter searches or prior external experimentation.
- VAL 2023–2024 and 2025+ lockbox were excluded.

## Romano–Wolf survivors

| Family | TP | DEV n | DEV mean R | Stepdown p |
|---|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3186 | 0.136 | 0.0025 |
| ytc_trend_pullback | 2R | 3219 | 0.093 | 0.0145 |

## Highest DSR estimates

| Family | TP | Daily Sharpe | DSR |
|---|---:|---:|---:|
| ytc_trend_pullback | 3R | 0.1002 | 0.9311 |
| ytc_trend_pullback | 2R | 0.0868 | 0.7946 |
| mack_second_entry_proxy | 3R | 0.0715 | 0.5743 |
| mack_second_entry_proxy | 2R | 0.0599 | 0.3603 |
| ytc_trend_pullback | 1R | 0.0604 | 0.3544 |
| op_mtf_structure_continuation | 3R | 0.0483 | 0.2125 |
| op_mtf_structure_continuation | 2R | 0.0482 | 0.2019 |
| m23_london_60m_orb_breakout | 3R | 0.0467 | 0.1884 |
| trend_pullback | 3R | 0.0473 | 0.1858 |
| brooks_h1_h2 | 3R | 0.0457 | 0.1804 |

## Interpretation

These are DEV-only research diagnostics. Romano–Wolf controls cross-candidate dependence through common block resampling; DSR uses an approximate daily-R Sharpe construction; CSCV PBO uses ten contiguous time blocks. None of these diagnostics substitutes for calibrated Ask/Bid execution, commission/slippage, news exclusions, full parameter-level nested walk-forward or an untouched lockbox.
No profitability approval is implied.
