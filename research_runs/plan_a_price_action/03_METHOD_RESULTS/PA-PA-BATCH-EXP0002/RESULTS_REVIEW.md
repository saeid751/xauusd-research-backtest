# PA-PA-BATCH-EXP0002 — 17-family independent portfolio screen

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488 (completed, success; triggered by push).
- Branch: `research/plan-a-independent-hypothesis-tests-20261230`.
- Artifact ID: `18258882884`; artifact name: `plan-a-price-action-portfolio-screen-20261230`.
- Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`.
- Source: 108 monthly M1 BID files; 3,211,071 unique rows after removing 11 identical cross-month duplicates; zero conflicting duplicate groups.
- 640,570 complete M5 bars; 17 families; 1,054,813 signals with confirmed swing; 123,990 executed trades.
- DEV: 2016–2022; VAL: 2023–2024; lockbox 2025+ untouched.
- Trade QA: 123,990 rows; no reported violations for entry after signal close, stop/ATR range, session, EOD, split boundaries, overlap, max trades/day or daily loss.

## Best descriptive VAL candidates

| Family | Target | Trades | Mean R | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|
| ICT displacement-qualified FVG | 2R | 591 | +0.1574 | 1.256 | 23 |
| ICT displacement-qualified FVG | 3R | 578 | +0.1684 | 1.238 | 22 |
| Geometric FVG continuation | 3R | 983 | +0.1047 | 1.145 | 54 |
| YTC trend-pullback proxy | 3R | 916 | +0.0349 | 1.047 | 58 |
| Mack second-entry proxy | 2R | 1,007 | +0.0218 | 1.033 | 57 |
| Mack second-entry proxy | 3R | 998 | +0.0220 | 1.030 | 74 |

These are uncorrected descriptive holdout results from a correlated hypothesis universe. The apparent ICT/FVG results are not a confirmed edge and require costs, news filters, multiple-testing correction and nested walk-forward before any approval.

## Coverage and exclusions

- M01 Al Brooks has its own corrected dedicated EXP0002 portfolio study; do not merge its metrics with this screen.
- M02–M08 have separate method reports in their result folders.
- M09 Bob Volman remains a separately labelled low-fidelity proxy candidate because authentic tick-chart structure is unavailable in the current M1 OHLC archive.
- M10 Volume Price Analysis and M11 Market Profile are adjacent/volume-dependent, not core pure price action; excluded until actual tick volume / volume-at-price source fields and semantics are verified.
- M12 Naked/classical PA is a cross-cutting approach, not an independent school; avoid duplicate counting.
- Mean-reversion z-score and volatility-expansion are benchmark hypotheses, not named PA schools.

## Limitations

BID-only zero-spread proxy; no Ask verification, costs, news exclusions, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation. M1 OHLC cannot establish true intrabar tick order; collisions use stop-first.

## Verdict

`COMPLETED_PROVISIONAL — NOT_APPROVED`.
