# M01 Al Brooks — PA-M01-EXP0002 Results Review

## Run identity
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52789728332
- Artifact ID: 18256004641; artifact SHA-256: 208ef52023936a20ea0fbcac0a85f35d7624615b40b55531e745818e43532c67
- Code revision: 99d7965ceee7795351b1e5c7e41609ff2b1c5c46
- Source archive SHA-256 verified against pinned digest adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.

## Data and execution
- 108 M1 monthly files, 3,211,071 unique rows; 11 identical cross-month duplicate rows removed; zero conflicting duplicate groups.
- 640,570 complete M5 bars; 131,961 signals across seven Brooks-style families.
- 22,062 trades across 21 family/target variants, with DEV and VAL reported separately (42 metric rows). DEV=2016–2022; VAL=2023–2024; 2025+ lockbox excluded.
- H1 regime uses the corrected overlap-aware range definition: 10-bar directional efficiency below 0.20 AND 10-pair mean adjacent-bar range Jaccard overlap above 0.25.
- 16/16 regression tests passed.

## Selected descriptive metrics
- H1/H2 3R: DEV n=819, mean +0.122R, PF 1.170; VAL n=292, mean +0.137R, PF 1.191; VAL max drawdown 37R.
- H1/H2 2R: DEV n=834, mean +0.073R, PF 1.115; VAL n=293, mean +0.034R, PF 1.052; VAL max drawdown 34R.
- Double top/bottom 1R: DEV n=416, mean +0.063R, PF 1.133; VAL n=138, mean +0.014R, PF 1.029.
- Wedge/three-push 2R: DEV n=1,712, mean +0.025R, PF 1.038; VAL n=547, mean +0.026R, PF 1.039.
- Failed-breakout reversal, trading-range edge reversal and trend-breakout families were negative in VAL across their tested target variants.

## Independent QA
- 22,062 trade rows independently checked: entry after signal close; allowed session entries only; stop distance 0.5–2.0 ATR; max two trades/day; minimum daily realized result -2R; no overlapping positions; exits no later than 16:00 ET and before split end. All checks passed.

## Verdict and limitations
PROVISIONAL_RESEARCH_ONLY — NOT_APPROVED. BID-only OHLC with zero-spread proxy; no independent Ask verification, commission, slippage, swap, latency or NFP/CPI/FOMC exclusion. No nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation. These metrics are descriptive and do not establish profitability.
