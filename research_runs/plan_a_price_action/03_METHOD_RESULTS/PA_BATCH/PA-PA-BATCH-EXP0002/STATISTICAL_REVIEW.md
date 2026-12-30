# PA-PA-BATCH-EXP0002 — Statistical Review

## Method
- 51 family/target hypotheses, DEV 2016–2022 only.
- 2,000 circular moving-block bootstrap resamples with 5-business-day blocks; daily PnL is clustered by New York date.
- One-sided tests of positive mean R; Holm family-wise correction across all 51 hypotheses.
- VAL 2023–2024 is descriptive only and was not used for selection.
- Cost stress subtracts 0.05R, 0.10R or 0.20R per trade; these are not broker-calibrated costs.

## Result
- 19/51 variants passed the simple DEV screen (at least 300 trades, positive mean R and PF above 1).
- Only 3/51 passed the first-pass Holm-adjusted p<0.05 threshold:

| Family | Target | DEV trades | DEV mean R | DEV PF | Holm p | DEV 95% block CI | VAL trades | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YTC trend-pullback proxy | 2R | 3,219 | +0.093 | 1.147 | 0.0255 | [0.045, 0.144] | 927 | +0.016 | 1.024 |
| YTC trend-pullback proxy | 3R | 3,186 | +0.136 | 1.190 | 0.0255 | [0.079, 0.200] | 916 | +0.035 | 1.047 |
| Mack second-entry proxy | 3R | 3,488 | +0.092 | 1.126 | 0.0490 | [0.034, 0.150] | 998 | +0.022 | 1.030 |

## Cost stress on DEV-Holm-significant variants

| Family | Target | VAL gross mean R | VAL net 0.05R | VAL net 0.10R | VAL net 0.20R |
|---|---:|---:|---:|---:|---:|
| Mack second-entry proxy | 3R | +0.022 | -0.028 | -0.078 | -0.178 |
| YTC trend-pullback proxy | 2R | +0.016 | -0.034 | -0.084 | -0.184 |
| YTC trend-pullback proxy | 3R | +0.035 | -0.015 | -0.065 | -0.165 |

All three DEV-significant variants lose their small VAL gross expectancy under even the 0.05R-per-trade cost stress. No cost value here is asserted to be the actual broker fee.

## VAL descriptive observations — not selection
- ICT displacement-FVG proxy had the largest VAL gross means: 3R n=578, mean +0.168R, PF 1.238; 2R n=591, mean +0.157R, PF 1.256.
- However, both ICT displacement-FVG DEV block-bootstrap intervals include zero and neither passed Holm correction. Do not select or tune on these VAL observations.

## Interpretation and limitations
This is a first-pass dependent-day moving-block bootstrap and Holm correction. It does not replace Romano–Wolf stepdown, nested walk-forward, Deflated Sharpe, PBO, WFE, sourced news exclusions, calibrated execution costs or lockbox validation. The test universe includes only this 17-family batch and does not account for every prior exploratory experiment. Cross-family dependence and the proxy nature of discretionary setups remain material. No strategy is approved as profitable.
