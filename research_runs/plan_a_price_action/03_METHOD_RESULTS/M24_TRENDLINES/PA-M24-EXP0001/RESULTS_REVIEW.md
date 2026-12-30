# M24 — Trendline Bounce / Break-Retest (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52849560545 — success.
- Artifact: `18282365179`; digest SHA-256 `f6eb5c7c374318c74746192ab848f7e501e36bf063f23e99a6f07776fc0bfcc3`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicates.
- 640,570 complete M5 bars; 39,020 signals; 15,158 trades; zero execution QA violations.
- 2025+ lockbox untouched.

## DEV and VAL results

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Trendline bounce | 1R | 2,520 | -0.013 | 0.973 | 761 | -0.007 | 0.987 |
| Trendline bounce | 2R | 2,423 | -0.018 | 0.973 | 737 | +0.014 | 1.020 |
| Trendline bounce | 3R | 2,373 | +0.017 | 1.023 | 729 | +0.081 | 1.111 |
| Trendline break/retest | 1R | 1,453 | +0.021 | 1.044 | 436 | +0.073 | 1.158 |
| Trendline break/retest | 2R | 1,438 | +0.060 | 1.092 | 432 | +0.104 | 1.165 |
| Trendline break/retest | 3R | 1,427 | +0.058 | 1.079 | 429 | +0.072 | 1.099 |

## Statistical and stability review

- 4/6 DEV variants passed the simple descriptive screen (n>=300, mean R>0, PF>1); 0/6 Holm-significant. Best DEV block CI for trendline break/retest 2R is [-0.016, 0.137], crossing zero.
- Romano–Wolf stepdown survivors: 0.
- Highest approximate DSR: 0.6059 (trendline break/retest 2R), far below 0.95.
- CSCV PBO: 0.4087 across 252 valid combinations (>0.25).
- Five rolling-origin folds selected trendline break/retest 2R in 5/5; next-year gross mean was positive in 4/5, but after 0.05R stress only 3/5. The first test year was negative (n=183, mean -0.033R, PF 0.952, net -0.083R). This is a limited family/target stability check, not full parameter-level nested walk-forward.
- Verdict: **EXPLORATORY_ONLY / NOT_APPROVED**. Trendline break/retest 2R is a follow-up candidate, not an approved setup.

## Limitations
Mechanical three-pivot lines do not reproduce discretionary chart drawing. BID-only zero-spread proxy; no Ask verification, calibrated execution costs or scheduled-news exclusions. Correlation with M07/M20 remains; final global multiple-testing correction required.
