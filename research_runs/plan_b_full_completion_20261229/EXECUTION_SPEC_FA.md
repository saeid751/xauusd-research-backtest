# Plan B — Full Pattern, Confluence and Robustness Completion

**Status:** implementation plan recorded; execution is gated only by re-acquiring the immutable 79,310,569-byte source archive on a fresh GitHub Actions runner.
**Parent evidence:** `research/litefinance-m1-m5-m30-completion-20261228`, commit `8d27d8b9f55880a151e70a6a1a8ebd3cd27e2989`.
**Data:** LiteFinance XAUUSD_l M1 BID only. Never mix with Dukascopy or another symbol.

## 1. Why the first pass is not a setup
The first pass tested ten heuristic families and generated 1,152,233 simulated trade rows. It is exploratory only. The best VAL row (Cup & Handle, M1, TP 1.5R, BE at 1R) has +0.0919R expectancy and PF 1.232, but DEV expectancy is +0.0034R with a CI crossing zero. It fails replication. The current simulator also enforces position/day limits separately per pattern/timeframe/parameter portfolio, so its outputs are not a single-account portfolio result.

## 2. Required detector coverage
Implement and document 28 classic families with causal, explicit geometry contracts:
1. Double Top; 2. Double Bottom; 3. Triple Top; 4. Triple Bottom;
5. Head and Shoulders; 6. Inverse Head and Shoulders;
7. Ascending Triangle; 8. Descending Triangle; 9. Symmetrical Triangle;
10. Broadening/Expanding Triangle; 11. Rising Wedge; 12. Falling Wedge;
13. Rising Channel; 14. Falling Channel; 15. Horizontal/Rectangle Range;
16. Bull Flag; 17. Bear Flag; 18. Bull Pennant; 19. Bear Pennant;
20. Cup and Handle; 21. Inverse Cup and Handle; 22. Rounding Bottom;
23. Rounding Top; 24. Diamond Top; 25. Diamond Bottom;
26. Island Reversal; 27. V-Top; 28. V-Bottom.

For every family provide Persian and English name, schematic, deterministic geometry contract, required pivots, confirmation time, neckline/trendline rules, breakout direction, invalidation, and synthetic unit tests. Include real OHLC chart examples selected from DEV/VAL, with success/failure/borderline examples. Do not claim all families are valid merely because code emits events.

## 3. Causality and event quality
- Pivot becomes available only at its right-confirmation bar. No retrospective timestamping.
- Every feature and threshold must be computed using data available at the signal timestamp.
- ATR warm-up must never be backfilled from future observations.
- Resampling must reject incomplete intervals; never fill-forward or synthesize bars.
- Record raw detections, exact duplicates, overlapping candidates, independent pattern instances, confirmed signals and executed trades separately.
- Deduplicate using explicit overlap rules and preserve the winning event plus all source references.
- Add null/negative controls and time-shuffled/permuted controls.

## 4. Unknown motif discovery
Run separate Shape-first and Path-aware searches, without using future returns or trade outcomes as labels:
- Normalize only with causal, train-fitted transforms.
- Search variable-length motifs and multiple scales on M1/M5/M30; use M30 as regime context, M5 as setup, M1 as trigger.
- Cluster motifs on DEV only; freeze definitions before VAL evaluation.
- Report motif stability, recurrence, separation, regime dependence, and out-of-sample recurrence.
- Map each discovered motif to its actual OHLC sequence and provide chart sheets.
- Compare unknown motifs against known-family detectors; label a motif “new” only if it is not a parameterized rediscovery of a known family.
- Do not use VAL to tune motif definitions; reserve 2025+ lockbox.

## 5. Trade simulation corrections
Replace current independent-per-family position controls with one chronological account-level portfolio per candidate strategy:
- one open position globally; maximum two entries per New York trading day;
- stop trading for the day at -2R; risk 0.5% equity per trade, compound equity sequentially;
- structural SL from pattern invalidation/pivot with tested ATR buffers 0.0, 0.1, 0.25, 0.5, 0.75;
- TP 1R, 1.5R, 2R, 3R; compare fixed, partial, break-even and causal structure-trailing exits;
- stop-first when SL and TP are both touched in one bar;
- no fill after a market closure or unobserved data gap; close by 16:00 New York;
- model BID/ASK correctly only if ASK is available. Until then label all outputs BID-proxy and do not call them executable PnL.

## 6. M30 → M5 → M1 confluence
Test three disjoint arms:
A. M30 regime + M5 pattern + M1 trigger.
B. M5 pattern + M1 trigger, without M30.
C. Independent M1, M5 and M30 baselines.
M30 context must be known before the M5 setup; M1 trigger must occur after M5 confirmation. No same-bar or future leakage. Compare trade counts, expectancy, PF, drawdown and stability.

## 7. Statistical acceptance
- DEV 2016–2022, VAL 2023–2024. Keep 2025+ closed as lockbox.
- Use nested chronological walk-forward with all selection/tuning inside each training fold.
- Correct the full tested family/parameter universe for multiple comparisons (e.g. Romano–Wolf or defensible alternative).
- Report DSR, PBO, WFE, block/day bootstrap CI, permutation and negative controls, ablations and parameter stability.
- Do not select the best VAL row and call it a strategy.
- Freeze acceptance gates before final evaluation: positive net expectancy with corrected lower CI > 0, PF threshold, sufficient OOS trade count, acceptable drawdown, stable folds and no material negative-control edge. Include realistic cost sensitivity when cost inputs become available.
- Lockbox may be opened only once after the complete candidate and rules are frozen.

## 8. Required outputs
Write only under `reports/path_b_litefinance/plan_b_full_completion_v1/`:
pattern_catalog_fa.md, pattern_schematics/, visual_examples/, contact_sheets/,
raw_events, deduplicated_events, independent_signals, trade ledger,
known_pattern_metrics.csv, unknown_motif_metrics.csv, confluence_ablation.csv,
walk_forward_folds.csv, statistical_tests.json, audit.json, SHA256SUMS and README.md.

## 9. Execution gate
The prior workflow used an ephemeral GitHub-hosted runner. Its source archive was not retained in the repository; only compact reports were committed. A fresh complete run therefore requires re-downloading the immutable 79,310,569-byte release asset and re-verifying SHA-256:
`adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
No raw files are modified. No data is deleted. No merge to main is authorized.
