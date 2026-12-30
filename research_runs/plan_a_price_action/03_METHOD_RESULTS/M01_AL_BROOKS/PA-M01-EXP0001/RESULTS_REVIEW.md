# PA-M01-EXP0001 — Initial Brooks-style execution study review

## Provenance
- Workflow: [52780449357](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52780449357) — success.
- Artifact ID: `18253557748`.
- Artifact ZIP SHA-256: `d2b9b424fa1c0cd613afa0261085aa3494db49c83843c8db00f9a066f54f2d0e`.
- Code revision: `0823460107bef0f0604e74e03f7bf71042176179`.
- Source archive SHA-256 verified by the workflow: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- 108 monthly M1 files, 2016-01..2024-12; 3,211,082 source rows; 11 identical cross-month duplicate copies removed; 3,211,071 unique rows; zero conflicting duplicate groups.
- H1/M15/M5/M1 roles respected; 640,570 complete M5 bars; 131,964 causal setup signals across seven families.
- 22,062 simulated trades across 21 separate family/target/split portfolios: DEV 16,847 and VAL 5,215. Counts across target variants are not unique signal counts.

## Execution-contract QA
Independent checks on the downloaded trade artifact found:
- 0 entries outside the two configured New York session windows.
- 0 stop-distance violations; observed stop/ATR range 0.5002–1.9998.
- Maximum 2 entries per New York day per candidate portfolio.
- Minimum daily realized result was -2.0R; the daily stop prevented further entries after that threshold.
- 0 overlapping positions within each independent family/target portfolio.
- 0 DEV/VAL boundary violations.
- 0 exits after 16:00 New York local time.
- PnL-R and target-price arithmetic matched the stored trades to floating-point tolerance.
- Exit reasons were SL, TP and a small number of time exits; same-minute SL/TP collisions use stop-first.

## Selected descriptive results
All values are before costs and news exclusions.

| Setup family | Target | DEV trades | DEV mean R | DEV PF | VAL trades | VAL mean R | VAL PF | VAL max DD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Brooks H1/H2 | 3R | 819 | +0.122 | 1.170 | 292 | +0.137 | 1.191 | 37R |
| Brooks H1/H2 | 2R | 834 | +0.073 | 1.115 | 293 | +0.034 | 1.052 | 34R |
| Brooks H1/H2 | 1R | 860 | +0.002 | 1.005 | 301 | +0.030 | 1.062 | 11R |
| Brooks L1/L2 | 1R | 773 | +0.001 | 1.003 | 182 | +0.066 | 1.141 | 8R |
| Double top/bottom | 1R | 416 | +0.063 | 1.133 | 138 | +0.014 | 1.029 | 14R |
| Wedge / three-push | 2R | 1,712 | +0.025 | 1.038 | 547 | +0.026 | 1.039 | 35R |
| Wedge / three-push | 3R | 1,688 | +0.045 | 1.061 | 539 | +0.029 | 1.038 | 44R |

The simple, uncorrected screen (at least 300 DEV trades, 100 VAL trades, positive mean R and PF > 1 in both splits) retains 7 of 21 family/target variants. This is not a statistical acceptance test.

Failed-breakout reversal, trading-range edge reversal and trend breakout were negative in VAL across the tested targets. Several other variants were close to break-even or had weak VAL profit factors.

## Critical limitations and corrections required
1. The source is BID-only. The simulator uses a zero-spread proxy based on the user's stated broker setting; ASK was not independently observed.
2. NFP/CPI/FOMC ±15-minute exclusions were not applied.
3. No commission, slippage, swap or latency model was included.
4. No multiple-testing correction, nested walk-forward, confidence intervals, DSR/PBO/WFE or lockbox validation was run. Twenty-one family/target variants were examined.
5. This EXP0001 artifact uses the v0.1 H1 trading-range classifier (low directional efficiency only), which did not satisfy the overlap condition in the method contract. The code has since been corrected in separate EXP0002 to require both efficiency <0.20 and 10-pair mean adjacent-H1 range Jaccard overlap >0.25. EXP0002 has not yet been run on full data; therefore the trading-range edge results in this EXP0001 report are not results for the corrected classifier.
6. H1/H2/L1/L2, double tops/bottoms and wedges are explicit OHLC approximations of discretionary Brooks concepts, not a complete reproduction. Their contracts require further expert review and pre-registration.
7. M1 OHLC cannot resolve the true tick sequence within a minute; stop-first is conservative for same-bar collisions.

## Follow-up correction
- Corrected implementation and frozen contract: `PA-M01-EXP0002`.
- Code revision: `31c05d7383216ba46eb594f8c0bee8e100193ab8`.
- A dedicated unit test distinguishes overlapping low-efficiency range bars from non-overlapping low-efficiency bars. Full-data rerun is pending and requires a fresh explicit approval for another archive transfer.

## Verdict
`PROVISIONAL_RESEARCH_ONLY — NOT_APPROVED`

The initial study produces a few positive descriptive DEV/VAL combinations, especially H1/H2 at 3R, but the effect sizes are modest, drawdowns can be large, and critical costs/news/statistical controls are absent. No live-trading or profitability claim is justified. The next step is to fix the regime-overlap contract and refine the Brooks definitions, then obtain approval for any additional full-data archive transfer before a new run.
