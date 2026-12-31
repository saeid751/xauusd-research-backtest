# PA-OP-EXP0001 — Final supplemental AI-opinion backtest report

**Status:** COMPLETED — NO APPROVED SETUP  
**GitHub Actions run:** https://github.com/saeid751/xauusd-research-backtest/actions/runs/52951181189  
**Artifact:** `plan-a-opinion-supplemental-global-20261231-354` (read back and inspected)  
**Branch:** `research/chatgpt-opinion-supplemental-tests-20261231`  
**Source:** LiteFinance `XAUUSD_l`, BID-only M1, archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.

## 1. Execution and QA

- Source files: 108 months, 2016-01 through 2024-12.
- M1 rows after identical cross-month de-duplication: 3,211,071; 11 identical boundary rows removed; zero conflicting duplicate groups.
- Complete M5 bars: 640,570.
- Eleven supplemental families, 33 family/target hypotheses (1R/2R/3R).
- 325,449 raw signals; 44,479 executed trades across DEV and VAL.
- Regression/self-test, Python compile, timestamp checks, causal-prefix invariance and trade QA passed.
- Trade QA violations: zero.
- 2025+ lockbox not used.
- Base fills are BID-only, zero-spread, no commission/slippage; no sourced news exclusion. This is not broker-net evidence.

## 2. Global multiple-testing result

The 33 new hypotheses were combined with the prior 321, for **354 total family/target hypotheses**.

- DEV simple descriptive flags (n>=300, mean R>0, PF>1): 70/354.
- Holm-adjusted significant hypotheses: **0/354**.
- Romano-Wolf stepdown survivors: only the two prior YTC Trend Pullback variants (3R and 2R); **none of the 33 new hypotheses survived**.
- Highest DSR in the full universe: YTC Trend Pullback 3R at 0.9311, below the project gate 0.95. Highest DSR among the new families: MTF continuation 3R at 0.21245.
- CSCV PBO: 0.2698 across 252 valid 5-of-10 block combinations, above the project maximum 0.25.
- Five rolling-origin folds selected a candidate in 5/5 folds; the selected method was gross-positive in 3/5 next-year tests and positive after 0.05R stress in only 2/5. The Mean-R WFE is a limited proxy, not a full equity-curve WFE.
- The global review remains DEV-only for selection; VAL is descriptive holdout.

## 3. Supplemental family results

The table shows the strongest DEV target for each new family, not a post-hoc approval. All values are gross zero-spread BID-side results; target variants and full per-split rows are in `metrics.csv`.

| Family | Best DEV target | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Judas sweep/reclaim | 1R | 1,654 | -0.029 | 0.944 | 491 | -0.026 | 0.948 | Reject |
| Tick-volume VWAP reversion | 2R | 3,541 | -0.011 | 0.984 | 1,006 | -0.082 | 0.883 | Reject |
| Fibonacci 61.8-78.6 continuation | 3R | 237 | +0.181 | 1.257 | 80 | -0.105 | 0.864 | Inconclusive/failed holdout; underpowered |
| Harmonic Gartley | 2R | 95 | +0.042 | 1.065 | 32 | -0.156 | 0.783 | Inconclusive; underpowered |
| Harmonic Bat | 3R | 32 | +0.125 | 1.174 | 7 | +0.714 | 2.250 | Inconclusive; extremely underpowered |
| Three-line-break proxy | 3R | 3,231 | +0.052 | 1.071 | 906 | +0.022 | 1.030 | Reject after costs and multiplicity |
| MTF structure continuation | 3R | 748 | +0.135 | 1.189 | 234 | -0.077 | 0.900 | Reject; holdout reverses |
| Pin/Engulfing at key level | 2R | 598 | -0.022 | 0.968 | 175 | -0.143 | 0.800 | Reject |
| ATR squeeze breakout | 3R | 108 | +0.593 | 1.985 | 28 | 0.000 | 1.000 | Inconclusive; below minimum sample |
| Causal motif KNN | 1R | 1,255 | +0.006 | 1.011 | 350 | +0.034 | 1.071 | Reject; no meaningful edge |
| ICT sweep+BOS+FVG retest | 1R/2R/3R | 1 | +1/+2/+3 | n/a | 0 | n/a | n/a | Not testable; one DEV trade only |

### Important candidate notes

- MTF continuation 2R/3R had unadjusted one-sided DEV p-values of 0.0255/0.0225, but Holm-adjusted p=1.0, Romano-Wolf stepdown p=0.8711/0.8861, DSR=0.2019/0.2125 and negative VAL means. It is not an edge.
- Three-line-break proxy 3R had unadjusted p=0.0370, but Holm p=1.0, Romano-Wolf p=0.9720, DSR=0.1130 and only +0.022R gross in VAL. It is also not a native Three-Line Break implementation.
- ATR squeeze 3R looks strongest in DEV (+0.593R) but has only 108 DEV and 28 VAL trades; it is not inferentially eligible and has zero VAL expectancy.
- ICT composite produced one DEV trade and no VAL trades. Its apparent +3R is not evidence.

## 4. Spread sensitivity

LiteFinance-only family/target universe: **333** (300 prior LiteFinance hypotheses + 33 supplemental; excludes 21 external Dukascopy 70-tick variants).

| Scenario | DEV net simple flags | DEV net Holm significant | VAL net-positive descriptive variants |
|---|---:|---:|---:|
| 26 spread points | 0/333 | 0/333 | 41/333 |
| 62 spread points | 0/333 | 0/333 | 16/333 |

No supplemental family passes the DEV net screen at either spread scenario. At 26 points, ATR squeeze 2R/3R remains positive in DEV (n=109/108) but is below the 300-trade gate and is negative/flat in VAL. At 62 points, the only positive new-family rows are the ICT composite's three target variants, each based on its single DEV trade; they are not inferentially eligible. All new-family rows with at least 300 DEV trades have negative net mean at 62 points.

The 26-point value is a user-supplied snapshot; 62 points is the archive p95 stress. The calculation is a fixed one-spread-per-round-trip approximation with point value USD 1/lot and contract size 100 oz, not a timestamp-aligned Ask/tick replay. Swap is zero per user-provided project configuration. Do not call these results exact broker costs.

## 5. Independence / overlap check

A post-run 60-minute same-direction episode grouping was applied to the 44,479 supplemental executed trades:
- 39,879 same-direction 60-minute episodes from 44,479 trades (average 1.115 trades per episode; per-family/per-target/per-split counts are in `episode_dependence_60m.csv`).
- The grouping reduces duplicated same-direction re-entries modestly for most families; VWAP and Three-Line Break have the largest clustering.
- This is a descriptive episode grouping, not a complete parent-market-event model or a replacement for path-level bootstrap.

## 6. Final verdict

**No new profitable setup is approved.** None of the 11 supplemental opinion families passed the combined requirements for minimum sample, multiple-testing correction, validation stability and spread sensitivity.

The only two Romano-Wolf survivors in the full 354-test universe remain prior YTC Trend Pullback 3R/2R, but they fail the DSR/PBO gates and the 26/62-point net-cost screens. They are not approved either.

Do not create an EA or claim a profitable setup from these results.

## 7. Remaining work — not silently marked complete

The opinion archive also includes MetaFibo and NDS methods, as well as algorithmic discovery and execution-policy recommendations. They are not part of PA-OP-EXP0001 and must be tested separately:
- MetaFibo public-source long strategy, MF Squeeze and MF Engulfing.
- NDS 1-2-3/Flag and Node-to-Node displacement sequencing.
- Matrix Profile, SAX/SFA, constrained DTW, Shapelets and causal regime discovery.
- Mechanical Elliott/Gann only after fixed causal rules exist.
- t+2 entry-delay stress, parent-event de-duplication, negative controls, path-level bootstrap and White Reality Check/Hansen SPA.
- Trailing stop, partial close and 2h/4h time-exit policies.
- Independent second-engine comparison and Ask/tick-level broker execution.

The previous MetaFibo workflow is not a completed backtest: its required `storage/xauusd-backtest-ready-2026-12-21` branch is currently absent from the repository, and its three historical Actions attempts failed before any job steps ran. A new test must use an available, verified dataset and must be clearly labeled as a BID-only or reconstructed-spread proxy if exact Ask data is unavailable.

## 8. Artifact files

- `opinion-supplemental/audit.json`
- `opinion-supplemental/metrics.csv`
- `opinion-supplemental/trades.csv`
- `opinion-supplemental/equity_curve.csv`
- `episode_dependence_60m.csv`
- `global-opinion-statistics/statistical_review.csv`
- `global-opinion-statistics/robustness/romano_wolf_stepdown.csv`
- `global-opinion-statistics/robustness/deflated_sharpe_by_candidate.csv`
- `global-opinion-statistics/robustness/cscv_pbo_combinations.csv`
- `global-opinion-statistics/nested_walkforward/nested_walkforward.csv`
- `spread-snapshot-26/statistical_review.csv`
- `spread-snapshot-62/statistical_review.csv`

No raw M1 data is copied into this result directory.
