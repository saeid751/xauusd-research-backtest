# PA-PA-BATCH-EXP0004 — Statistical review

- Candidate family/target tests: 69.
- Simple DEV screen flags: 25 (n>=300, mean R>0, PF>1).
- Holm-significant DEV hypotheses: 1.
- Bootstrap: 2,000 five-business-day moving-block resamples, seed 20261230.
- One-sided tests of positive mean R; Holm correction across all 69 family/target candidates.
- VAL is descriptive holdout only and is never used for candidate selection.
- Cost scenarios (0.05R/0.10R/0.20R) are hypothetical per-trade penalties, not measured broker fees.

## Only DEV candidate surviving Holm

| Family | TP | DEV n | DEV mean R | DEV PF | Holm p | 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback | 3R | 3,186 | +0.136 | 1.190 | 0.0345 | [+0.076, +0.198] |

Its VAL holdout is weak: n=916, gross mean +0.0349R, PF 1.047. After the 0.05R penalty, VAL mean is -0.0151R; at 0.10R it is -0.0651R; at 0.20R it is -0.1651R. It is not approved.

## The Strat M12 family outcomes

No M12 variant survives Holm; every M12 adjusted p-value is 1.0. The best VAL row is 3-1-2 at 3R (373 trades, +0.1260R, PF 1.175), but DEV mean is only +0.0256R, its 95% block CI [-0.0674, +0.1149] crosses zero and its adjusted p is 1.0. The 1-2-2 RevStrat 3R row has DEV +0.0514R and VAL +0.0431R, but VAL net mean is -0.0069R at 0.05R penalty.

## Interpretation

This is first-pass dependent-day moving-block bootstrap plus Holm correction. It is not Romano–Wolf stepdown, DSR, PBO, full nested parameter-level walk-forward, full equity-curve WFE or lockbox validation. No strategy is approved.
