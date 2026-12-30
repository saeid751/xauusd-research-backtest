# PA-PA-GLOBAL-EXP0003 — Expanded 117-hypothesis global validation

## Verdict

**NOT_APPROVED — no profitable setup established.** This review expands the global family-wise search universe to include the 23-family PA portfolio, corrected Brooks EXP0002, five M10 VPA hypotheses and four M11 TPO hypotheses. M10 and M11 are adjacent methods, not pure price-action schools; they are included in the global correction so the search universe is not selectively narrowed after seeing their results.

## Immutable evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52837814526
- Conclusion: success.
- Artifact ID: `18277265890`.
- Artifact ZIP SHA-256: `dcfd2ed31367536ab1bec82ba24f857b778998803871b79e5898586eaa04d1d0`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Inputs: 23-family portfolio workflow 52797519367; Brooks EXP0002 workflow 52789728332; M10 workflow 52835530868 (byte-identical trade/metric output independently reproduced by corrected contiguous-M5 workflow 52837272091); M11 workflow 52836926114.
- DEV 2016–2022 for inference; VAL 2023–2024 descriptive only; 2025+ lockbox untouched.

## Global DEV inference

- 117 family/target hypotheses.
- 42 simple screen flags (DEV n>=300, positive mean R, PF>1).
- **0/117 Holm-adjusted p-values below 0.05.**
- YTC trend-pullback 3R and 2R have Holm-adjusted p=0.0585 each, just above the 0.05 threshold. Their DEV means are +0.136R and +0.093R respectively.
- Romano–Wolf stepdown, using common 5-business-day block resampling across the 114 candidates with DEV trades, retains YTC 3R (p=0.0015) and 2R (p=0.0105). This is a different, dependence-aware correction and does not override the failed VAL cost gate.
- Approximate DSR using the actual 114-candidate universe: YTC 3R 0.9682; YTC 2R 0.8836. DSR is calculated from daily aggregate R and is not broker-net equity Sharpe.
- CSCV PBO = 0.3294 across 252 valid 5-of-10 block combinations; this exceeds the pre-agreed PBO ceiling 0.25.
- Five rolling-origin folds selected a candidate in all five; selected candidate had positive next-year gross mean in only 3/5 folds and positive mean after 0.05R stress in 3/5. This is a family/target selection check, not full parameter-level nested walk-forward.

## Holdout and cost stress

| Candidate | DEV n | DEV mean / PF | Holm p | VAL n | VAL mean / PF | VAL net after 0.05R |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback 2R | 3,219 | +0.093R / 1.147 | 0.0585 | 927 | +0.016R / 1.024 | -0.034R |
| YTC trend pullback 3R | 3,186 | +0.136R / 1.190 | 0.0585 | 916 | +0.035R / 1.047 | -0.015R |

Both Romano–Wolf survivors fail the 0.05R VAL cost stress. Neither meets the minimum net expectancy gate. No VAL result was used to select or tune a candidate.

## M10 / M11 contribution

- M10 VPA adds 15 hypotheses. Its 3 simple DEV flags all fail Holm; its strongest DEV row (effort/result 3R, +0.125R, PF 1.174) has VAL mean -0.029R and zero Holm significance.
- M11 TPO adds 12 hypotheses. It has zero simple DEV flags at n>=300 and zero Holm significance. Its highest VAL row (value-area acceptance breakout 3R, n=46, +0.478R) is a small descriptive holdout and below the DEV minimum-trade screen.
- Neither adjacent method changes the global decision.

## Interpretation and limitations

This review is not a profitability approval. M10 uses LiteFinance broker tick activity, not consolidated traded volume. M11 constructs TPO from M1 high-low ranges and does not observe the tick path inside a bracket. All underlying LiteFinance portfolio runs are BID-only zero-spread proxies; independent Ask verification and calibrated historical execution costs remain absent. Scheduled-news exclusions, full parameter-level nested walk-forward, full equity-curve WFE and lockbox validation remain outstanding.

**Decision:** retain every result, reject all current candidates for deployment, and do not promote YTC 2R/3R or the positive M10/M11 VAL rows. Any revised rule must receive a new experiment ID and enter the next family-wise testing universe.
