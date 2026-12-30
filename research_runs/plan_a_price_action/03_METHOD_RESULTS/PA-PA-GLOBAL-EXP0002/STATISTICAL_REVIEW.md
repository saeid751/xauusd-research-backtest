# Global DEV statistical review — 90 hypotheses

- Universe: 90 family/target candidates: 69 from the 23-family batch and 21 corrected Brooks variants.
- 39 candidates passed the simple DEV screen (n>=300, mean R>0, PF>1).
- Exactly two passed Holm-adjusted p<0.05 after 2,000 five-business-day moving-block bootstrap resamples.

| Family | TP | DEV n | DEV mean R | DEV PF | Holm p | 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3,186 | +0.136 | 1.190 | 0.0450 | [+0.077, +0.196] |
| ytc_trend_pullback | 2R | 3,219 | +0.093 | 1.147 | 0.0450 | [+0.046, +0.139] |

Brooks H1/H2 3R (n=819, +0.122R, PF 1.170) does not survive correction. Double-top/bottom 3R (n=407, +0.110R, PF 1.153) also fails. Mack second-entry 3R has Holm p=0.0880.

## VAL cost stress

| Family | TP | VAL n | Gross mean R | PF | Net mean at 0.05R |
|---|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 2R | 927 | +0.016 | 1.024 | -0.034 |
| ytc_trend_pullback | 3R | 916 | +0.035 | 1.047 | -0.015 |

Both global DEV survivors lose positive VAL expectancy under the 0.05R penalty. The penalties are hypothetical R-based sensitivity scenarios, not measured broker costs.

This is a first-pass dependent-day moving-block bootstrap plus Holm correction, not Romano–Wolf, DSR, PBO, full nested parameter walk-forward or lockbox validation. No strategy is approved.
