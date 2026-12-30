# PA-PA-BATCH-EXP0003 — 19-family price-action batch

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52795443770 — completed successfully.
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`; code revision: `70e5da662e713bb16b4051d4005c70d9915332d1`.
- Artifact ID: `18260171949`; artifact SHA-256: `41737aa890a69321774105983405ae938fb0261e32ca9a2abc96b75640cf4adc`; size: 8,766,136 bytes.
- Immutable source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Data: 108 monthly M1 files, 3,211,071 unique rows after removing 11 identical cross-month duplicate rows; zero conflicting duplicate groups; 640,570 complete M5 bars.
- Event screen: 19 families × 4 timeframes × 3 horizons × 2 splits = 456 event-metric rows; 1,368 session-conditioned rows.
- Portfolio screen: 19 families, 1,058,861 eligible signals with confirmed M5 swing, 124,627 trades across 114 family/target/split metrics (DEV 96,650; VAL 27,977).
- Trade QA: 124,627 trades; zero reported violations. Entry after signal close, confirmed swing stop 0.5–2.0 ATR, allowed sessions, one open position per candidate, max two trades/day, -2R daily stop, 16:00 ET exit, split boundaries and stop-first same-M1-bar rule.
- Lockbox 2025+ remained untouched.

## Method coverage

This batch adds M09 Bob Volman First Break and Tipping Point OHLC proxies to the previous 17-family portfolio screen. All metrics for the original 17 families are byte-for-byte numerically unchanged from PA-PA-BATCH-EXP0002; the expanded 57-test hypothesis universe changes the Holm-adjusted significance results.

- M01 Al Brooks remains in its own dedicated corrected EXP0002 study.
- M02–M08 retain their separate method reports under their method-specific result folders.
- M09 has a separate report: `03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-PA-BATCH-EXP0003/RESULTS_REVIEW.md`.
- M10 VPA and M11 Market Profile remain excluded from core pure PA and blocked pending validated volume / volume-at-price data.
- M12 Naked/classical PA remains a cross-cutting approach, not a separate school.
- Mean-reversion Z2 and volatility expansion remain benchmark hypotheses, not named PA schools.

## Statistical review

- 57 DEV family/target hypotheses; 19 simple screen flags.
- Five-business-day moving-block bootstrap, 2,000 resamples, one-sided positive-mean test, Holm correction across all 57 hypotheses.
- Only two variants survive Holm-adjusted p < 0.05: YTC trend-pullback 2R (Holm p 0.0285) and 3R (Holm p 0.0285).
- Their VAL gross means are only +0.0162R and +0.0349R; under a hypothetical 0.05R-per-trade penalty they become -0.0338R and -0.0151R. They are not robust after even this simple stress.
- Mack second-entry 3R narrowly fails Holm (adjusted p 0.0550).
- Neither M09 Volman proxy passes the DEV sample-size screen or statistical correction.

See `STATISTICAL_REVIEW.md` for the complete DEV candidate table, confidence intervals and cost stress.

## Verdict and remaining limits

`COMPLETED_PROVISIONAL — NOT_APPROVED`. No price-action setup is approved as profitable. This batch uses BID-only OHLC and zero-spread proxy, without independent Ask fills, calibrated commission/slippage/swap/latency, NFP/CPI/FOMC exclusions, Romano–Wolf stepdown, nested walk-forward, DSR/PBO/WFE or lockbox validation. M1 OHLC cannot recover true intrabar tick order. M09 remains a proxy, not a faithful tick-chart test.
