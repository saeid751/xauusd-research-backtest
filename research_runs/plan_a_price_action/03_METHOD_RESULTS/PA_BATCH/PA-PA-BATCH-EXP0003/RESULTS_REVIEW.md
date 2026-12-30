# Plan A — 19-Family Price-Action Batch Results

## Run identity
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52795443770 — success.
- Artifact ID: 18260171949; SHA-256: 41737aa890a69321774105983405ae938fb0261e32ca9a2abc96b75640cf4adc.
- Code revision: 70e5da662e713bb16b4051d4005c70d9915332d1.
- Pinned source archive SHA-256 verified: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.

## Coverage
- 19 signal families: 17 PA-related families plus two benchmark hypotheses (mean-reversion z-score and volatility expansion).
- Event screen: 456 rows (19 families × 4 timeframes × 3 horizons × 2 splits).
- Portfolio screen: 114 rows (19 families × 3 targets × 2 splits), 124,627 trades (DEV 96,650; VAL 27,977).
- 108 monthly M1 files, 3,211,071 unique rows, 11 identical cross-month duplicates removed, zero conflicting duplicate groups; 640,570 complete M5 bars; 1,058,861 eligible M5 signals with confirmed structural stops.
- DEV=2016–2022; VAL=2023–2024 descriptive only; 2025+ lockbox untouched.

## Execution and QA
- M5 signal, next-observed M1 entry, last confirmed M5 swing stop; reject stops outside 0.5–2.0 ATR; 1R/2R/3R targets; 0.5% risk; one position; max two trades/day; -2R daily stop; London 02–05 and NY AM 07–10; 16:00 ET close; stop-first same-M1 collision.
- All 124,627 trade rows passed independent QA: signal before entry; allowed sessions; 0.5–2 ATR stop; max two/day; daily realized loss no worse than -2R; no overlapping positions; exits by 16:00 ET and before split end.

## Selected results
- Within the 57 family/target DEV hypotheses, 19 passed the simple screen (n>=300, mean R>0, PF>1); only YTC trend-pullback 2R and 3R passed the first-pass one-sided moving-block bootstrap + Holm p<0.05.
- YTC 2R: DEV n=3,219, mean +0.093R, PF 1.147; VAL n=927, mean +0.016R, PF 1.024.
- YTC 3R: DEV n=3,186, mean +0.136R, PF 1.190; VAL n=916, mean +0.035R, PF 1.047.
- Both YTC variants turn negative in VAL after a 0.05R-per-trade stress (-0.034R and -0.015R). No broker cost is asserted by this stress.
- ICT displacement-FVG 3R/2R had the strongest VAL descriptive means (+0.168R/+0.157R; PF 1.238/1.256), but DEV block-bootstrap intervals include zero and neither passed Holm. Do not select on VAL.

## Bob Volman M1 proxies
- First Break proxy: DEV 1R n=146 mean +0.041R PF 1.086; 2R n=145 mean -0.048R PF 0.929; 3R n=145 mean +0.021R PF 1.028. VAL counts were 52 per target; results were mixed.
- Tipping Point proxy: only 13 DEV trades and 2 VAL trades per target. The positive VAL outcomes are far too under-sampled to be evidence.
- These are M1 OHLC proxies, not the original 70-tick Volman method.

## Verdict
COMPLETED_PROVISIONAL_SCREEN — NOT_APPROVED. BID-only zero-spread proxy; no calibrated costs, news exclusions, independent Ask verification, Romano–Wolf, nested walk-forward, DSR/PBO/WFE or lockbox validation. No method is approved as profitable.
