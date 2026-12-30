# Plan A status — 2026-12-30

## Corrected first-pass data run
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`
- Workflow run: `52731709780`, success.
- Artifact: `plan-a-independent-hypothesis-screen-20261230`, ID `18231329368`.
- Artifact SHA-256: `506ef37da8e5cfb006ce4fae8b264345532923cfe29a123dff682a5c9a7c73a4`.
- Immutable source archive SHA-256 verified by runner: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Scope processed: 108 monthly M1 files (2016-01..2024-12), 3,211,082 source rows; 11 identical cross-month duplicate copies removed; 3,211,071 rows remain; zero conflicting duplicate groups.
- Splits: DEV 2016–2022, VAL 2023–2024. 2025+ lockbox excluded.
- This artifact contains the original corrected 6-family screen, not the additional families subsequently coded below.

## Corrected first-pass implementation and result
- Removed duplicate `momentum_breakout` family (it duplicated `market_structure_break`).
- Corrected horizon exit to the exact requested observed bar.
- Enforced strict split boundaries for both entry and exit.
- Candidate flags use DEV only; VAL is descriptive holdout only.
- 144 metric rows: 6 families × 4 timeframes × 3 horizons × 2 splits; 72 DEV-only screening records.
- 26/72 DEV-only flags were positive; 19/72 also had positive VAL means in a descriptive, post-screen comparison. These are not strategy approvals.
- Full first-pass results and limitations: `CORRECTED_FIRST_PASS_REVIEW.md`.

## Expanded Plan A hypotheses (code added after the first-pass run)
The signal engine now includes 9 families:
1. market-structure break
2. liquidity-sweep reversal
3. trend pullback
4. mean-reversion Z=2
5. three-candle FVG continuation
6. volatility expansion
7. engulfing reversal
8. inside-bar breakout
9. causal Order Block retest

New OB contract: displacement closes beyond the prior 20-bar extreme with body >=1.5 times the prior-bar ATR; zone is the last opposite candle in the preceding five bars; signal occurs only on a later zone-touch bar that closes beyond the zone boundary in the displacement direction; first retest only, within 20 bars. No future bar is used to form or confirm the signal. Full definitions: `HYPOTHESIS_CONTRACTS.md`.

## Verification of expanded code
- CI run `52748973183`: success; 9/9 tests passed (latest code revision; includes end-to-end session assignment).
- Tests cover no-fill resampling, unique directional signal families, engulfing and inside-bar behavior, OB retest causality, DST-aware session buckets, next-bar entry, split isolation, and exact horizon exit.
- Added separate DST-aware session-conditioned outputs for LONDON 02:00–05:00 and NY_AM 07:00–10:00 New York local time, plus OTHER. Session is assigned at next-bar entry time; these do not change global DEV-only flags.
- The expanded 9-family + session-conditioned code has NOT yet been run on the full historical dataset. The 6-family artifact must not be presented as including these new hypotheses.

## Still outstanding
- Full-data validation of session-conditioned results and sourced NFP/CPI/FOMC exclusions.
- Additional FVG/OB variants and other classical price-action hypotheses, each with frozen definitions and tests.
- ASK-side execution, spread/slippage/commission/swap, executable SL/TP, intrabar path and daily risk controls.
- Overlap-aware inference, confidence intervals, multiple-testing correction, nested walk-forward, DSR/PBO/WFE, and an untouched lockbox test.
- No setup is approved and no profitability claim is made.
- A full-data run of the expanded 9-family engine requires another ~75.6 MiB source archive transfer. The prior explicit download approval was used for run `52731709780`; obtain fresh approval before another archive transfer.
