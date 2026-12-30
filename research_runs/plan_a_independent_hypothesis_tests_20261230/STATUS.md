# Plan A status — 2026-12-30

## Current state
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`
- Initial full-data run: GitHub Actions run `52730251151`, success.
- Initial artifact: `plan-a-independent-hypothesis-screen-20261230`, artifact ID `18232715496`.
- Source: LiteFinance XAUUSD_l BID, immutable release archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Coverage: 108 monthly files, 3,211,071 M1 rows after removing 11 identical cross-month duplicate copies; no conflicting duplicate groups.
- Splits: DEV 2016–2022, VAL 2023–2024. 2025+ lockbox excluded.

## Important invalidation
The first result artifact is exploratory and MUST NOT be used for setup selection:
1. `market_structure_break` and `momentum_breakout` were identical signals, double-counting one hypothesis.
2. Forward-return exit indexing was one bar too late.
Both defects were corrected in the branch after the initial run. The duplicate family was removed and the horizon exit now lands on the exact requested observed bar.

## Verification after correction
- Isolated CI run `52730649291`: success.
- 4 tests passed, including no-fill resampling, directional/unique signal families, next-bar entry, and exact horizon alignment.

## Next required step
A full-data rerun is required to produce corrected Plan A metrics. It would download the same 79,310,569-byte source archive again because GitHub hosted runners are ephemeral. Do not start that repeated archive transfer without fresh explicit approval. No strategy is approved from the initial exploratory output.
