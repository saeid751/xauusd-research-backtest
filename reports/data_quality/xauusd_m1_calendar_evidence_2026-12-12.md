# XAUUSD M1 - evidence-based gap audit (PR #23)

Date: 2026-12-12 UTC
Range verified: `2003-05` .. `2026-11` (283 months, 566 files). `2026-12` stays PARTIAL and is excluded.
Mode: read-only. No download, no extraction, no rewrite, no synthetic candle.

## Method

A gap is `CLOSED_VERIFIED` only when one dated calendar entry covers the whole missing
window. Verdicts carry source file, entry id, reason and window. Gap length, weekday
name and generic US holiday lists are never evidence. Everything else is `UNVERIFIED`.

Expected-open minutes are now counted only inside the real archive coverage, taken
from the first and last archived timestamp and the manifest month list.

- Coverage start: `2003-05-05T00:01:00Z` (first archived minute; May 2003 starts mid-week).
- Coverage end: last archived minute of `2026-11`.
- The three session runs before `2003-05-05T00:01Z`, 2,761 minutes in total, are not
  missing data and are no longer reported.

Evidence inventory: 94 dated windows from
`data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json` (87),
`dukascopy_xauusd_breaks_2017_manual.json` (1) and `xauusd_documented_overrides.json`.
First window `2016-12-25T23:00Z`, last `2026-11-29T22:59Z`.

## Result: NOT_READY_UNVERIFIED_GAPS

| Side | Gaps | Gap minutes | CLOSED_VERIFIED runs | Verified minutes | UNVERIFIED runs | Unverified minutes |
|------|------|-------------|----------------------|------------------|-----------------|--------------------|
| BID | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |
| ASK | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |

The UNVERIFIED count is independent of the expected-open number and did not change
with this fix.

## Expected-open missing minutes

| Side | Old value (whole calendar month) | Fixed value (inside coverage) | Difference | Runs old | Runs fixed |
|------|----------------------------------|-------------------------------|------------|----------|------------|
| BID | 13,910 | 11,149 | 2,761 | 643 | 640 |
| ASK | 13,910 | 11,149 | 2,761 | 643 | 640 |

Why: the old code used the full calendar month for `2003-05`, so it counted 2,761
expected minutes before the archive begins as missing. Those minutes form the three
extra runs. Every other month is unchanged, so the whole difference is 2,761 minutes
and 3 runs. The fixed value matches the reference 11,149 minutes and 640 runs.

## Two missing-minute numbers (different definitions)

| Definition | Per side | Field |
|------------|----------|-------|
| Gap minutes: sum of (first present - last present - 1) over 1,632 gaps; includes closed-market time | 2,035,190 | `gap_minutes_total` |
| Expected-open minutes inside coverage, as 640 UTC runs | 11,149 | `expected_open_missing_minutes` |

The second number is model output from the project session calendar. It is not proof
that the market was closed, and the two numbers are never added.

## 2014-04-20 21:59 UTC print

Recorded per side under `documented_boundary_exceptions`: flat OHLC, volume 0.0004,
`inside_verified_closure: false`, class `PROVIDER_BOUNDARY_PRINT`. It stays a separate
documented exception and is not closure evidence.

## Raw archive unchanged

SHA-256 of all 566 monthly CSVs recomputed after the fix and compared with
`manifest.json`: 566 files, 0 mismatches. No file was created, changed or deleted.

## Tests

- Python 3.12.3: `pytest tests/test_xauusd_m1_calendar_evidence.py` -> 12 passed.
- Python 3.11: **BLOCKED**, no 3.11 interpreter in this environment.
- New tests: partial month start, partial month end, full month, and the length-only
  tests that prove length cannot verify a gap.

## CI

| Run | Conclusion | Note |
|-----|-----------|------|
| 48921833377 | failure | about 3 seconds, too short for the dependency step |
| 48914018716 | BLOCKED | job log not readable here |

Root cause of both failures: **BLOCKED**. No guess is recorded.

## Two independent answers

(a) Structural integrity of the raw data: PASS. 566 files, 0 SHA-256 mismatch, 0 row
count mismatch, 0 duplicate timestamps, strict order, valid OHLCV, identical BID/ASK
timestamp sets.

(b) Calendar correctness and readiness for charts/backtest: NOT READY. 1,610 gaps per
side (1,985,236 minutes) have no dated closure evidence.

No storage change, no release, no backtest, main untouched, PR not merged.
