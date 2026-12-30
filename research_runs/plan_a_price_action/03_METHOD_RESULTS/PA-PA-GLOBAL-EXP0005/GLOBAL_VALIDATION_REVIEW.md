# PA-PA-GLOBAL-EXP0005 — Final 189-hypothesis global validation

<badge color="warning">NOT APPROVED</badge>

## Verdict

No profitable setup is established. The corrected global review includes exactly **189 unique family/target hypotheses**. The workflow's hard assertion passed: 189 rows and 189 distinct family-target keys. No candidate satisfies all statistical, holdout-cost and stability requirements.

## Immutable evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845705783
- Conclusion: success.
- Artifact ID: `18279617792`.
- Artifact ZIP SHA-256: `d537bf4a283f8c8db4bd56c4136fd69abeb8766e8df399b49a0b595b39f4314a`.
- Source archive SHA-256 for LiteFinance runs: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- DEV 2016–2022 for inference; VAL 2023–2024 descriptive only; 2025+ lockbox untouched.
- Registered universe: 69 base batch variants + 21 Brooks + 15 M10 VPA + 12 M11 TPO + 36 M14–M16 + 3 M15 Big Belt + 6 M14 TTE/Ledge + 18 M15 M5 + 9 M17–M18 = 189.
- The 189 family/target keys include related/adjacent price-volume methods and benchmark controls; they are not 189 distinct broad schools.

## Global DEV inference

- 189 registered hypotheses; 51 simple DEV screen flags (n>=300, positive mean and PF>1).
- **0/189 Holm-adjusted p-values below 0.05.**
- YTC trend-pullback 3R has Holm p=0.0945; 2R has p=0.1879. Neither crosses 0.05.
- Romano–Wolf stepdown retains two dependent candidates: YTC 3R (p=0.0010) and YTC 2R (p=0.0090). These are not Holm-significant.
- Approximate DSR using 189 registered trials: YTC 3R 0.9539; YTC 2R 0.8468. DSR is a daily-aggregate-R approximation, not broker-net equity Sharpe.
- CSCV PBO = 0.3413 across 252 valid 5-of-10 block combinations; this exceeds the pre-agreed ceiling 0.25.
- Robustness return matrix contains 174 active candidates; the other 15 registered hypotheses produced no trades and remain in the 189-trial denominator.

## Holdout and cost stress

| Candidate | DEV n | DEV mean / PF | Holm p | VAL n | VAL mean / PF | VAL net after 0.05R |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback 2R | 3,219 | +0.093R / 1.147 | 0.1879 | 927 | +0.016R / 1.024 | -0.034R |
| YTC trend pullback 3R | 3,186 | +0.136R / 1.190 | 0.0945 | 916 | +0.035R / 1.047 | -0.015R |

Both Romano–Wolf survivors fail the 0.05R VAL cost stress. DSR 3R exceeds 0.95 but does not override the failed PBO and holdout-cost gates.

## Rolling-origin stability

- Five rolling-origin folds selected a candidate in all five.
- Selected candidate next-year gross mean was positive in 3/5 folds.
- Selected candidate remained positive after +0.05R stress in only 2/5 folds.
- This is family/target selection stability, not full parameter-level nested walk-forward. The reported WFE is a mean-R proxy, not a full equity-curve WFE.

## Interpretation and limitations

- LiteFinance portfolio results remain BID-only zero-spread proxies; independent Ask verification and calibrated spread/commission/slippage/swap/latency remain absent.
- No scheduled-news exclusions.
- M10 uses broker tick activity, not consolidated traded volume. M11 TPO uses OHLC range approximation, not true volume-at-price.
- M09 Bob Volman 70-tick Dukascopy results are a separate external-feed study and are deliberately excluded from this LiteFinance global family.
- Full parameter-level nested walk-forward and lockbox validation remain outstanding.

**Decision:** retain every method result, reject all current candidates for deployment, and do not promote YTC 2R/3R or any positive VAL-only row. Any rule revision receives a new experiment ID and enters the next multiple-testing universe.
