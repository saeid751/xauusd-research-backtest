# XAUUSD M1 - evidence-based gap audit (PR #23)

Date: 2026-12-12 UTC
Range verified: 2003-05 .. 2026-11 (283 months, 566 files). 2026-12 stays PARTIAL and is excluded.
Mode: read-only. No download, no extraction, no rewrite, no synthetic candle.

## Method

A gap is `CLOSED_VERIFIED` only when one dated calendar entry covers the whole missing
window. Verdicts carry source file, entry id, reason and window. Gap length, weekday
name and generic US holiday lists are never evidence. Everything else is `UNVERIFIED`.

Expected-open minutes are counted only inside the real archive coverage, taken from the
first and last archived timestamp and the manifest month list.

- Coverage start: `2003-05-05T00:01:00Z` (May 2003 starts mid-week).
- The three session runs before that timestamp, 2,761 minutes, are not missing data.

Evidence: 94 dated windows, first `2016-12-25T23:00Z`, last `2026-11-29T22:59Z`.

## Result: NOT_READY_UNVERIFIED_GAPS

| Side | Gaps | Gap minutes | CLOSED_VERIFIED | Verified minutes | UNVERIFIED | Unverified minutes |
|------|------|-------------|-----------------|------------------|------------|--------------------|
| BID | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |
| ASK | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |

The UNVERIFIED count is independent of the expected-open number and did not change.

## Expected-open missing minutes

| Side | Before | After | Difference | Runs before | Runs after |
|------|--------|-------|------------|-------------|------------|
| BID | 13,910 | 11,149 | 2,761 | 643 | 640 |
| ASK | 13,910 | 11,149 | 2,761 | 643 | 640 |

Reason: the old code used the full calendar month for 2003-05 and counted 2,761
session minutes before the archive starts. Those minutes are the three extra runs.
The fixed value matches the reference 11,149 minutes and 640 runs.

## Two missing-minute numbers

| Definition | Per side |
|------------|----------|
| Gap minutes over 1,632 gaps, includes closed-market time | 2,035,190 |
| Expected-open minutes inside coverage, 640 UTC runs | 11,149 |

## 2014-04-20 21:59 UTC print

Recorded per side under `documented_boundary_exceptions`: flat OHLC, volume 0.0004,
`inside_verified_closure: false`, class `PROVIDER_BOUNDARY_PRINT`. Not closure evidence.

## Raw archive unchanged

SHA-256 of all 566 monthly CSVs recomputed after the fix: 566 files, 0 mismatches
against `manifest.json`.

## Tests

- Python 3.12.3: `pytest tests/test_xauusd_m1_calendar_evidence.py` -> 12 passed.
- Python 3.11: **BLOCKED**, no 3.11 interpreter here.
- New: partial month start, partial month end, full month, length-only cases.

## CI

| Run | Conclusion | Note |
|-----|-----------|------|
| 48921833377 | failure | about 3 seconds, too short for the dependency step |
| 48914018716 | BLOCKED | job log not readable here |

Root cause: **BLOCKED**. No guess is recorded.

## Two independent answers

(a) Structural integrity of the raw data: PASS.

(b) Calendar correctness and readiness for charts/backtest: NOT READY. 1,610 gaps per
side (1,985,236 minutes) have no dated closure evidence.

No storage change, no release, no backtest, main untouched, PR not merged.
