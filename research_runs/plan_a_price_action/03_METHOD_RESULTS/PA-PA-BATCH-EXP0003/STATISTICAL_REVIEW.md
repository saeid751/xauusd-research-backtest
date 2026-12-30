# PA-PA-BATCH-EXP0003 — Statistical Review

- Candidate family/target tests: 57.
- DEV-only simple screen flags (n >= 300, mean R > 0, PF > 1): 19.
- DEV-only Holm-adjusted p < 0.05: 2.
- Bootstrap: 2,000 moving-block resamples, 5 business-day block length; seed 20261230.
- P-values are one-sided tests of positive mean R; Holm correction is applied across all 57 DEV family/target tests.
- VAL is descriptive holdout only and was not used for candidate selection.
- Costs are stress scenarios in R per trade (0.05R, 0.10R, 0.20R), not broker-calibrated fees.

## DEV-only candidates surviving Holm

| Family | TP | DEV n | DEV mean R | DEV PF | Holm p | DEV 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3,186 | 0.136 | 1.190 | 0.0285 | [0.077, 0.196] |
| ytc_trend_pullback | 2R | 3,219 | 0.093 | 1.147 | 0.0285 | [0.045, 0.143] |

Mack second-entry 3R has DEV mean +0.092R and PF 1.126, but Holm p = 0.0550; it does not pass the 0.05 threshold.

## VAL cost stress for DEV-selected candidates

| Family | TP | VAL n | VAL gross mean R | VAL PF | Net mean at 0.05R | Net mean at 0.10R | Net mean at 0.20R |
|---|---:|---:|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 2R | 927 | +0.016 | 1.024 | -0.034 | -0.084 | -0.184 |
| ytc_trend_pullback | 3R | 916 | +0.035 | 1.047 | -0.015 | -0.065 | -0.165 |

Neither candidate retains positive expectancy at a 0.05R-per-trade penalty. No strategy is approved.

## Interpretation

This is a first-pass dependent-day moving-block bootstrap and Holm correction across 57 DEV hypotheses. It does not replace Romano–Wolf stepdown, nested walk-forward, Deflated Sharpe, PBO, WFE or lockbox validation. No strategy is approved by this report.
