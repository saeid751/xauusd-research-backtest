# XAUUSD M1 - evidence-based gap audit (PR #23)

Date: 2026-12-12 UTC
Range verified: 2003-05 .. 2026-11 (283 months, 566 files). 2026-12 stays PARTIAL and is excluded.
Mode: read-only. No download, no extraction, no rewrite, no synthetic candle.

## Method change

A gap is `CLOSED_VERIFIED` only when one dated calendar entry covers the whole
missing window. Each verdict carries source file, entry id, reason and window.
Gap length, weekday name and generic US holiday lists are never used as evidence.
Everything else is `UNVERIFIED`.

Evidence inventory: 94 dated windows from
`data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json` (87),
`dukascopy_xauusd_breaks_2017_manual.json` (1) and `xauusd_documented_overrides.json`.
First window 2016-12-25T23:00Z, last 2026-11-29T22:59Z.

## Result: NOT_READY_UNVERIFIED_GAPS

| Side | Gaps | Gap minutes | CLOSED_VERIFIED runs | Verified minutes | UNVERIFIED runs | Unverified minutes |
|------|------|-------------|----------------------|------------------|-----------------|--------------------|
| BID | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |
| ASK | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |

BID and ASK are identical: same gaps, 0 only-BID, 0 only-ASK timestamps. Each of the
1,610 unverified gaps is listed in the JSON report with date, UTC window, minutes,
last and first present timestamp, and why it has no evidence.

Main reason: the dated provider calendar starts at 2016-12-25. No dated entry exists
for 2003-05 .. 2016-12, so those gaps are not certified.

## Two missing-minute numbers

| Definition | Per side | Field |
|------------|----------|-------|
| Gap minutes, sum of (first present - last present - 1); includes closed-market time | 2,035,190 | `gap_minutes_total` |
| Expected-open minutes from the project session calendar, as 643 UTC runs | 13,910 | `expected_open_missing_minutes` |

The second number is model output, not proof of a market closure. The two are never mixed.

## 2014-04-20 21:59 UTC print

Recorded per side under `documented_boundary_exceptions`: flat OHLC, volume 0.0004,
`inside_verified_closure: false`, class `PROVIDER_BOUNDARY_PRINT`. It is kept as a
documented exception and is not counted as closure evidence.

## CI

| Run | Head | Conclusion | Note |
|-----|------|-----------|------|
| 48921833377 | bdf3e4e | failure | 3 seconds between create and update, too short for the dependency step |
| 48914018716 | - | BLOCKED | job log not readable from this session |

Root cause of both failures: **BLOCKED**. No guess is recorded.

## Tests

- Python 3.12.3: `pytest tests/test_xauusd_m1_calendar_evidence.py` -> 9 passed.
- Python 3.11: **BLOCKED**, no 3.11 interpreter here.
- `test_length_alone_never_verifies_a_gap` covers 2, 60, 1440, 3000 and 10080 minute gaps.

## Two independent answers

(a) Structural integrity of the raw data: PASS. 566 files, 0 SHA-256 mismatch, 0 row
count mismatch, 0 duplicate timestamps, strict order, valid OHLCV, identical BID/ASK
timestamp sets, no duplicate timestamp across months.

(b) Calendar correctness and readiness for charts/backtest: NOT READY. 1,610 gaps
per side (1,985,236 minutes) have no dated closure evidence.

No storage change, no release, no backtest, main untouched, PR not merged.
