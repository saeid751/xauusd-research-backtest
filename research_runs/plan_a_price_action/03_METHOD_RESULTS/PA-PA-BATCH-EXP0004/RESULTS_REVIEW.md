# PA-PA-BATCH-EXP0004 — 23-family price-action batch

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52797519367 — completed successfully.
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`; code revision: `8b1c2d788e990fbb650af6cb782edee4032b9c9b`.
- Artifact ID: `18261635050`; artifact size: 10,963,435 bytes; SHA-256: `9c9a62334406cd931b5f0019c6a1ce08ebbe15102c86dc771f2d047f27822695`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Source: 108 M1 monthly files; 3,211,071 unique rows after 11 identical cross-month duplicate copies removed; zero conflicting duplicate groups; 640,570 complete M5 bars.
- Event screen: 23 families × 4 timeframes × 3 horizons × 2 splits = 552 event-metric rows; 1,656 session-conditioned rows.
- Portfolio screen: 23 families, 1,150,868 eligible signals with confirmed M5 swing, 155,847 trades across 138 family/target/split metrics (DEV 121,247; VAL 34,600).
- Trade QA: zero reported violations for signal-close timing, stop/ATR range, session, EOD, split boundaries, overlap, max trades/day and daily loss.
- Lockbox 2025+ remained untouched.

## Method coverage

- M01 Al Brooks remains a separate dedicated study.
- M02–M08 retain method-specific results in their own folders.
- M09 Bob Volman: two M1-source OHLC proxies completed in EXP0003; not native 70-tick method.
- M12 The Strat: four bar-sequence proxies completed in `M12_THE_STRAT/PA-M12-EXP0001/RESULTS_REVIEW.md`.
- M13 Naked/classical PA is a cross-cutting approach, not a separate school.
- M10 VPA and M11 Market Profile remain adjacent/volume-dependent and are excluded pending validated tick-volume / volume-at-price semantics.
- The original 19 families' portfolio metrics are identical to EXP0003; only four M12 The Strat families were added.

## Statistical review

- 69 DEV family/target hypotheses; 25 passed the simple screen (n>=300, positive mean R, PF>1).
- 2,000 five-business-day moving-block bootstrap resamples; one-sided positive-mean test; Holm correction across all 69 candidates.
- Only one candidate survives Holm: YTC trend-pullback 3R (DEV n=3,186, mean +0.136R, PF 1.190, adjusted p=0.0345).
- Its VAL mean is +0.0349R, PF 1.047, and becomes -0.0151R under a hypothetical 0.05R-per-trade penalty. It is not approved.
- No The Strat family survives Holm.

See `STATISTICAL_REVIEW.md` and the separate M12 result file for full tables.

## Verdict and limitations

`COMPLETED_PROVISIONAL — NOT_APPROVED`. No price-action setup is approved as profitable. BID-only zero-spread proxy; no independent ASK verification, calibrated commission/slippage/swap/latency, scheduled-news exclusion, Romano–Wolf stepdown, full nested parameter-level walk-forward, DSR/PBO/full equity-curve WFE or lockbox validation. M1 OHLC cannot reconstruct tick order. M09 and M12 remain method proxies, not full faithful reproductions.
