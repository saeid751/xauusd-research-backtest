# PA-PA-GLOBAL-EXP0004 — Corrected 153-hypothesis global validation

## Verdict

**NOT_APPROVED — no profitable setup established.** This is the corrected global review after adding Joe Ross, Naked Forex and James16 and fixing inferential minimum-sample eligibility. The 153 registered hypotheses comprise 69 variants from the 23-family portfolio, 21 Brooks variants, 15 M10 VPA variants, 12 M11 TPO variants and 36 M14–M16 variants.

## Immutable evidence

- Corrected workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841062468
- Conclusion: success.
- Artifact ID: `18278527217`.
- Artifact ZIP SHA-256: `204b2857bab0aed04f37f628a647ec3c7b5abfe0016f7f613d8b760f6a2c38a0`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- DEV 2016–2022 for inference; VAL 2023–2024 descriptive only; 2025+ lockbox untouched.
- All p-values for hypotheses with fewer than 300 DEV trades are set to 1.0 before Holm adjustment; low-sample hypotheses remain in the family-wise denominator.

## Global DEV inference

- 153 family/target hypotheses; 44 simple DEV screen flags (n>=300, positive mean and PF>1).
- **0/153 Holm-adjusted p-values below 0.05.**
- YTC trend-pullback 3R and 2R have Holm-adjusted p=0.0765; neither crosses 0.05.
- Romano–Wolf stepdown retains YTC 3R (p=0.0010) and 2R (p=0.0080). This dependence-aware result differs from Holm; both candidates still fail the holdout cost gate.
- Approximate DSR using 153 registered trials: YTC 3R 0.9603; YTC 2R 0.8628. DSR is a daily-aggregate-R approximation, not broker-net equity Sharpe.
- CSCV PBO = 0.3135 across 252 valid 5-of-10 block combinations; this exceeds the pre-agreed PBO ceiling 0.25.
- Five rolling-origin folds selected a candidate in all five; selected candidate had positive next-year gross mean in 3/5 and remained positive after 0.05R stress in 3/5. This is family/target selection stability, not full parameter-level nested walk-forward.

## Holdout and cost stress

| Candidate | DEV n | DEV mean / PF | Holm p | VAL n | VAL mean / PF | VAL net after 0.05R |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback 2R | 3,219 | +0.093R / 1.147 | 0.0765 | 927 | +0.016R / 1.024 | -0.034R |
| YTC trend pullback 3R | 3,186 | +0.136R / 1.190 | 0.0765 | 916 | +0.035R / 1.047 | -0.015R |

Both Romano–Wolf survivors fail the 0.05R VAL cost stress. No candidate meets all pre-agreed gates. No VAL result was used to select or tune a candidate.

## New methods M14–M16

- Joe Ross: 1-2-3 breakout 2R/3R are the only simple screen flags from the new methods, but means/PF remain below acceptance thresholds and Holm is not significant. Ross Hook DEV is negative.
- Naked Forex: Wammies/Moolahs and Bend Trade produced zero trades in the frozen proxy; active patterns are under-sampled or fail VAL consistency.
- James16: no simple DEV screen flag; positive VAL rows are below 300 trades.
- These 36 variants are included in the 153-test global correction.

## Interpretation and limitations

M10 uses broker tick activity, not consolidated traded volume. M11 TPO uses OHLC range approximation, not true volume profile. M14–M16 are deterministic H1 OHLC proxies. LiteFinance portfolio runs are BID-only zero-spread proxies; independent Ask verification and calibrated historical execution costs remain absent. Scheduled-news exclusions, full parameter-level nested walk-forward, full equity-curve WFE and lockbox validation remain outstanding.

**Decision:** retain every result, reject all current candidates for deployment, and do not promote YTC 2R/3R or any positive VAL-only row. Any revised rule must receive a new experiment ID and enter the next family-wise testing universe.
