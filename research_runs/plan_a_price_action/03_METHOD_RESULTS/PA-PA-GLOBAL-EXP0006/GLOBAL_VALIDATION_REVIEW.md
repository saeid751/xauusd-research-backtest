# PA-PA-GLOBAL-EXP0006 — Final 195-hypothesis global validation

<badge color="warning">NOT APPROVED</badge>

## Verdict

No profitable setup is established. The corrected global review includes exactly **195 unique family/target hypotheses**; the workflow's hard assertion passed. No candidate satisfies all statistical, holdout-cost and stability requirements.

## Immutable evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52846827572
- Conclusion: success.
- Artifact ID: `18279924789`.
- Artifact ZIP SHA-256: `7c4cb326d59bca408c8390d32b6219a2d8dc3a1072cdc15eb2d6214d920192cf`.
- Source archive SHA-256 for LiteFinance runs: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- DEV 2016–2022 for inference; VAL 2023–2024 descriptive only; 2025+ lockbox untouched.
- Registered universe: 69 base batch variants + 21 Brooks + 15 M10 VPA + 12 M11 TPO + 36 M14–M16 + 3 M15 Big Belt + 6 M14 TTE/Ledge + 18 M15 M5 + 9 M17–M18 + 6 M19 supply/demand = 195.
- These are family/target hypotheses across the registered research universe, including related price-volume frameworks and benchmark controls; they are not 195 distinct broad schools.

## Global DEV inference

- 195 registered hypotheses; 51 simple DEV screen flags (n>=300, positive mean and PF>1).
- **0/195 Holm-adjusted p-values below 0.05.**
- YTC trend-pullback 3R has Holm p=0.0975; 2R has Holm p=0.2909. Neither crosses 0.05.
- Romano–Wolf stepdown retains two dependent candidates: YTC 3R (p=0.0010) and YTC 2R (p=0.0090). These are not Holm-significant.
- Approximate DSR using 195 registered trials: YTC 3R 0.9529; YTC 2R 0.8443. DSR is a daily-aggregate-R approximation, not broker-net equity Sharpe.
- CSCV PBO = 0.3254 across 252 valid 5-of-10 block combinations; this exceeds the pre-agreed ceiling 0.25.
- Robustness return matrix contains 180 active candidates; the other 15 registered hypotheses produced no trades and remain in the 195-trial denominator.

## Holdout and cost stress

The two Romano–Wolf survivors remain the same YTC trend-pullback candidates:

| Candidate | DEV n | DEV mean / PF | Holm p | VAL n | VAL mean / PF | VAL net after 0.05R |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback 2R | 3,219 | +0.093R / 1.147 | 0.2909 | 927 | +0.016R / 1.024 | -0.034R |
| YTC trend pullback 3R | 3,186 | +0.136R / 1.190 | 0.0975 | 916 | +0.035R / 1.047 | -0.015R |

Both Romano–Wolf survivors fail the 0.05R VAL cost stress. DSR 3R exceeds 0.95 narrowly but does not override the failed PBO and holdout-cost gates.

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
