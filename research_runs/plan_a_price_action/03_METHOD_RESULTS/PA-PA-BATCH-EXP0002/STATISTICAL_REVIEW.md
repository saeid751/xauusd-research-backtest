# PA-PA-BATCH-EXP0002 — preregistered DEV bootstrap and VAL cost stress

- Source artifact: [workflow 52792153488] (https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488)
- Artifact ID: `18258882884`; SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`.
- Reproduction source: `scripts/path_a/analyze_pa_batch_statistics.py`, run against the artifact's `trades.csv` and `metrics.csv`.
- 51 family/target hypotheses; 19 passed the simple DEV screen (at least 300 trades, positive mean R and PF > 1).
- DEV inference: 2,000 five-business-day moving-block bootstrap resamples; one-sided test of positive mean R; Holm step-down correction across all 51 DEV candidates.
- Exactly 3/51 DEV hypotheses survived Holm-adjusted p < 0.05.

## DEV candidates surviving Holm

| Method proxy | Target | DEV trades | DEV mean R | DEV PF | 95% moving-block CI | Holm p |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback | 2R | 3,219 | +0.0932 | 1.147 | [+0.0447, +0.1441] | 0.0255 |
| YTC trend pullback | 3R | 3,186 | +0.1363 | 1.190 | [+0.0788, +0.2000] | 0.0255 |
| Mack second-entry proxy | 3R | 3,488 | +0.0916 | 1.126 | [+0.0342, +0.1496] | 0.0490 |

## Frozen VAL cost stress for the three DEV-selected candidates

| Method proxy | Target | VAL trades | Gross mean R | Gross PF | Net mean at 0.05R penalty | Net PF at 0.05R |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback | 2R | 927 | +0.0162 | 1.024 | -0.0338 | 0.951 |
| YTC trend pullback | 3R | 916 | +0.0349 | 1.047 | -0.0151 | 0.981 |
| Mack second-entry proxy | 3R | 998 | +0.0220 | 1.030 | -0.0280 | 0.964 |

At 0.10R and 0.20R penalties all three deteriorate further. These penalties are hypothetical R-based sensitivity scenarios, not measured broker commissions or slippage.

## Interpretation and verdict

The three methods pass a DEV-only multiple-testing screen, but all three lose their small positive VAL expectancy under even the 0.05R-per-trade stress. Therefore none is approved as a robust profitable setup. The apparent VAL ICT displacement-FVG means are not used for selection; VAL was held out, and those variants did not survive DEV Holm correction.

This analysis is a first-pass five-day moving-block bootstrap plus Holm correction. It is not Romano–Wolf stepdown, Deflated Sharpe, PBO, WFE, nested walk-forward, or a lockbox test. It does not establish profitability. Source remains BID-only; no Ask-side verification, calibrated execution costs, or scheduled-news exclusions were applied.
