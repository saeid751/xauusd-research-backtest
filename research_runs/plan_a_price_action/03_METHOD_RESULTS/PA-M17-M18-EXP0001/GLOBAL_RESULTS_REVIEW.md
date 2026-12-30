# PA-M17-M18-EXP0001 — DIBS and Turtle Soup results

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52843937787
- Artifact: `18279986144`; ZIP SHA-256 `68f88396314917e859f0350e9483b771b3ac6e96cdfecb7de8ce999837f69248`.
- Source: LiteFinance XAUUSD_l M1, SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed.
- 51,116 complete H1 bars and 2,201 New York session-day bars; 2,040 eligible signals.
- 2,147 portfolio executions summed across family/target/split variants; zero execution QA violations.
- 9 family/target hypotheses; 3 simple DEV screen flags, 0 Holm-significant, 0 Romano–Wolf survivors.

## Method-specific results

| Method | DEV | VAL | Inference |
|---|---|---|---|
| DIBS 1R | n=578, +0.033R, PF1.069 | n=129, -0.004R, PF0.993 | Fails expectancy/PF gates |
| DIBS 2R | n=562, +0.087R, PF1.141 | n=129, +0.008R, PF1.013 | Positive DEV does not persist; DSR 0.494; no Holm/RW |
| DIBS 3R | n=558, +0.098R, PF1.142 | n=128, -0.041R, PF0.942 | VAL negative; no Holm/RW |
| Turtle Soup 20-day failure | n=4 | n=1 | Insufficient sample; not testable for profitability |
| Turtle Soup Plus One | n=12 | n=4 | Insufficient sample and negative mean across targets |

- DIBS rolling-origin selected in 4/5 folds; next-year gross positive in 3/4 selected folds, but +0.05R stress positive in only 2/4.
- DIBS DSR top estimate 0.4938 (2R); PBO 0.0000 is based on a limited fixed-candidate set and is not sufficient evidence of robustness.
- No method passes global inference, holdout cost or stability requirements. No strategy approved.

## Limitations
DIBS skips inside bars straddling the 06:00 UTC open because M1 OHLC cannot identify which of two orders triggered first. Turtle Soup uses a New York 17:00 ET session-day proxy and fixed-R exits. All tests are BID-only zero-spread, without Ask verification, commission/slippage/latency or scheduled-news exclusions. 2025+ lockbox untouched.
