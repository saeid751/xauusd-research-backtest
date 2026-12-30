# Plan A status — 2026-12-30

## Current state
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`
- Corrected full-data run: GitHub Actions run `52731709780`, success.
- Corrected artifact: `plan-a-independent-hypothesis-screen-20261230`, artifact ID `18231329368`.
- Artifact SHA-256: `506ef37da8e5cfb006ce4fae8b264345532923cfe29a123dff682a5c9a7c73a4`.
- Source: LiteFinance XAUUSD_l BID, immutable release archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; runner verified this checksum.
- Source coverage: 108 monthly M1 files (2016-01..2024-12), 3,211,082 source rows; 11 identical cross-month duplicate copies removed; 3,211,071 rows remain; zero conflicting duplicate groups.
- Splits: DEV 2016–2022, VAL 2023–2024. 2025+ lockbox excluded.
- Result dimensions: 6 distinct families × 4 timeframes (M1/M5/M15/H1) × 3 horizons (5/10/20 bars) × 2 splits = 144 metric rows; 72 DEV-only screening records.

## Corrected implementation and verification
- Removed duplicate `momentum_breakout` family (it duplicated `market_structure_break`).
- Corrected horizon exit to the exact requested observed bar.
- Enforced strict split boundaries for both entry and exit; DEV events cannot consume VAL bars and VAL events cannot consume 2025+ lockbox bars.
- Candidate flags use DEV only. VAL is descriptive holdout only and does not influence candidate selection.
- CI run `52731620959`: success; 5/5 tests passed (compile, no-fill resampling, unique directional signals, next-bar entry/split boundary, exact horizon).
- Full-data workflow run `52731709780`: success; source checksum verified; 188 M1 archive members extracted, 108 in-scope months processed; artifact uploaded successfully.

## Corrected screen interpretation
- 26/72 DEV-only screen flags are positive (minimum 100 events and positive DEV mean).
- 19/72 have positive mean in both DEV and VAL as a descriptive post-screen observation; this is not a selection rule.
- The 19 include small average returns; several have negative VAL medians or sub-50% win rates. Mean return alone is not evidence of tradable edge.
- No setup is approved. These are overlapping forward-return event studies, not a portfolio backtest.

## Limitations / next work
- BID-only; ASK, spread, slippage, commission and swap are absent.
- No executable SL/TP or intrabar path simulation.
- Overlapping events are dependent; no multiple-testing correction, confidence intervals, nested walk-forward, DSR/PBO/WFE, or independent final lockbox test.
- Current first-pass families do not yet include systematic Order Block variants, session-specific hypotheses, news-event filters, or a full classical price-action family.
- Do not use VAL to tune or select. Expand hypotheses and define executable contracts on DEV, then use a new untouched validation design.
- Any further full-data rerun requires a fresh explicit approval because the hosted runner is ephemeral and repeats the ~75.6 MiB source archive transfer.
