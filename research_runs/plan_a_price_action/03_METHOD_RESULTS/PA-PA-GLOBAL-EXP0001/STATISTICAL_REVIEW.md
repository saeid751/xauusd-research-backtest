# Global DEV statistical review — 78 hypotheses

- Universe: 78 family/target candidates combining 57 PA batch variants and 21 corrected Brooks variants.
- 33 candidates passed the simple DEV screen (n>=300, mean R>0, PF>1).
- Only two passed Holm-adjusted p<0.05 after 2,000 five-business-day moving-block bootstrap resamples.

| Family | TP | DEV n | DEV mean R | DEV PF | Holm p | 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3186 | 0.136 | 1.190 | 0.0390 | [0.073, 0.199] |
| ytc_trend_pullback | 2R | 3219 | 0.093 | 1.147 | 0.0390 | [0.044, 0.141] |

Brooks H1/H2 3R (n=819, mean +0.122R, PF 1.170) does not survive correction across the combined universe. Mack second-entry 3R (n=3488, mean +0.092R, PF 1.126) has Holm p=0.0760 and also fails.

## VAL cost stress

| Family | TP | VAL n | Gross mean R | PF | Net mean at 0.05R |
|---|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 2R | 927 | +0.016 | 1.024 | -0.034 |
| ytc_trend_pullback | 3R | 916 | +0.035 | 1.047 | -0.015 |

Neither global DEV survivor retains positive VAL expectancy at a 0.05R-per-trade stress. Cost penalties are hypothetical sensitivity assumptions, not measured broker costs.

This is first-pass moving-block bootstrap plus Holm correction, not Romano–Wolf, DSR, PBO, full nested walk-forward or lockbox validation. No strategy is approved.
