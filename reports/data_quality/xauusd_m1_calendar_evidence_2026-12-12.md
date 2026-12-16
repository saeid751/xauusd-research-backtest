# XAUUSD M1 - evidence-based gap audit (PR #23)

Date: 2026-12-12 UTC
Branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`
Range verified: `2003-05` .. `2026-11` (283 months, 566 files). `2026-12` stays PARTIAL and is excluded.
Mode: read-only. No download, no extraction, no rewrite, no synthetic candle.

## Method

A gap is `CLOSED_VERIFIED` only when one dated calendar entry covers the whole missing
window. Gap length, weekday name and generic US holiday lists are never evidence.
Everything else is `UNVERIFIED`.

Expected-open minutes are counted only inside the real archive coverage, taken from the
first and last archived timestamp and the manifest month list. Coverage starts at
`2003-05-05T00:01:00Z`, so the three session runs before that point are not missing data.

## Result: NOT_READY_UNVERIFIED_GAPS

| Side | Rows | Gaps | Gap minutes | CLOSED_VERIFIED | Verified minutes | UNVERIFIED | Unverified minutes |
|------|------|------|-------------|-----------------|------------------|------------|--------------------|
| BID | 10,364,649 | 1,632 | 2,035,190 | 27 | 57,290 | 1,605 | 1,977,900 |
| ASK | 10,364,649 | 1,632 | 2,035,190 | 27 | 57,290 | 1,605 | 1,977,900 |

BID and ASK are identical: same rows, same gaps, same minutes.

## Expected-open missing minutes (this branch)

| Side | Minutes | Runs |
|------|---------|------|
| BID | 4,952 | 627 |
| ASK | 4,952 | 627 |

## Why these values differ from the earlier report

The earlier report ran on the `research/combined-10y-21m-backtest-2026-12-10` checkout
and gave 11,149 minutes and 640 runs. This branch carries a larger calendar:

- `data/calendar/xauusd_documented_overrides.json`: 20 entries here, 3 on the research branch.
- New `data/calendar/us_high_impact_events_2003-05-01_2026-11-30.json` and `.csv`.
- `market_sessions.py` changed by +56 / -9 lines.

More dated closures mean more verified gaps (22 to 27) and fewer expected-open minutes
(11,149 to 4,952; 640 to 627 runs). Both reports are internally consistent; the numbers
depend on the calendar files of the checkout. This file describes this branch only.

## Two missing-minute numbers (different definitions)

| Definition | Per side | Field |
|------------|----------|-------|
| Gap minutes over 1,632 gaps, includes closed-market time | 2,035,190 | `gap_minutes_total` |
| Expected-open minutes inside coverage, 627 UTC runs | 4,952 | `expected_open_missing_minutes` |

## 2014-04-20 21:59 UTC print

Recorded per side under `documented_boundary_exceptions`: flat OHLC, volume 0.0004,
`inside_verified_closure: false`, class `PROVIDER_BOUNDARY_PRINT`.

## Raw archive unchanged

`data/output/xauusd_all/manifest.json` SHA-256 starts with `931116e97e9efc6c051f`.
All 566 monthly CSVs were rehashed and compared with the manifest; the JSON report and
the run log record the mismatch count.

## Tests

- Python 3.12.3: `pytest tests/test_xauusd_m1_calendar_evidence.py` -> 16 passed.
- Python 3.11: **BLOCKED**, no 3.11 interpreter in this environment.
- New integration tests call `missing_session_runs()` directly: partial month start,
  partial month end, full month, and a hole inside coverage.

## CI

Run `48924686339`: **BLOCKED**. This session has no tool that returns job logs, so the
failure cause is not determined and no cause is guessed.

## Two independent answers

(a) Structural integrity of the raw data: PASS.

(b) Calendar correctness and readiness for charts/backtest: NOT READY. 1,605 gaps per
side (1,977,900 minutes) have no dated closure evidence.

No storage change, no release, no backtest, main untouched, PR not merged.
