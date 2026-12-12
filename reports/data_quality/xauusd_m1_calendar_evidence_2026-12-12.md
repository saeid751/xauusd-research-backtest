# XAUUSD M1 - evidence-based gap audit (PR #23)

Date: 2026-12-12 UTC
Branch target: `fix/xauusd-candle-gap-root-cause-2026-12-12`
Range verified: `2003-05` .. `2026-11` (283 months, 566 files)
Excluded: `2026-12` stays PARTIAL and is outside this verdict.
Mode: read-only. No download, no extraction, no rewrite, no synthetic candle.

## Method change

The earlier audit classified a gap as closed when its length was large or when the
day was a generic US holiday. That is not evidence for XAUUSD. The new
`classify_gap()` returns `CLOSED_VERIFIED` only when one dated calendar entry covers
the whole missing window. Each verdict carries the source file, entry id, reason and
window. Everything else is `UNVERIFIED`.

Evidence inventory (all files hashed in the JSON report):

- `data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json`: 87 dated provider entries.
- `data/calendar/dukascopy_xauusd_breaks_2017_manual.json`: 1 documented closure.
- `data/calendar/xauusd_documented_overrides.json`: documented close windows.
- Total: 94 dated windows, first `2016-12-25T23:00Z`, last `2026-11-29T22:59Z`.

## Result: NOT_READY_UNVERIFIED_GAPS

| Side | Gaps | Gap minutes | CLOSED_VERIFIED runs | Verified minutes | UNVERIFIED runs | Unverified minutes |
|------|------|-------------|----------------------|------------------|-----------------|--------------------|
| BID | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |
| ASK | 1,632 | 2,035,190 | 22 | 49,954 | 1,610 | 1,985,236 |

BID and ASK are identical: same 1,632 gaps, 0 BID-only timestamps, 0 ASK-only
timestamps. Every one of the 1,610 remaining gaps is listed in the JSON report with
date, UTC window, minutes, last present timestamp, first present timestamp, and the
reason it is unverified.

Main reason: the dated provider calendar starts at `2016-12-25`. No dated entry
exists for 2003-05 .. 2016-12, so those gaps cannot be certified from repository
evidence. They are not closed by assumption.

## Two different missing-minute numbers

| Definition | Value per side | Where |
|------------|----------------|-------|
| Gap minutes: sum of (first present - last present - 1) over all 1,632 gaps; includes closed-market time | 2,035,190 | `gap_minutes_total` |
| Expected-open minutes: minutes the project session calendar marks open but the archive lacks, as 643 UTC runs | 13,910 | `expected_open_missing_minutes`, `expected_open_missing_run_list` |

The two numbers measure different things and are never mixed. The session calendar
itself is an assumption-based model; it is used only for the second number, and that
number is reported as model output, not as proof of a market closure.

## 2014-04-20 21:59 UTC print

Recorded separately in JSON under `documented_boundary_exceptions`, one entry per side:

| File | UTC | OHLC | Volume | Inside dated closure | Class |
|------|-----|------|--------|----------------------|-------|
| XAUUSD_2014-04_M1_BID.csv | 2014-04-20T21:59:00Z | 1298.22 flat | 0.0004 | false | PROVIDER_BOUNDARY_PRINT |
| XAUUSD_2014-04_M1_ASK.csv | 2014-04-20T21:59:00Z | 1298.78 flat | 0.0004 | false | PROVIDER_BOUNDARY_PRINT |

The nested check result is now explicit: these rows sit outside the session calendar
and outside any dated closure window, so they are kept as a documented exception,
separately from the gap verdict. They are not counted as verified closure evidence.

## CI

| Run | Workflow | Head | Conclusion | Note |
|-----|----------|------|-----------|------|
| 48921833377 | Extraction regression tests | `bdf3e4e` | failure | created 02:52:58Z, updated 02:53:01Z: about 3 seconds, too short for the dependency step |
| 48914018716 | not inspected | - | BLOCKED | log download is not available to this session |

Job logs are not readable here, so the failure root cause is **BLOCKED**, not guessed.
The workflow matrix runs Python 3.11 and 3.12.

## Local test result

- Python 3.12.3: `pytest tests/test_xauusd_m1_calendar_evidence.py` -> 9 passed.
- Python 3.11: **BLOCKED**, no 3.11 interpreter in this environment.

Tests added (`tests/test_xauusd_m1_calendar_evidence.py`):
`test_length_alone_never_verifies_a_gap` (2, 60, 1440, 3000, 10080 minutes),
`test_weekend_length_gap_without_evidence_is_unverified`,
`test_dated_entry_covering_whole_window_verifies_gap`,
`test_partial_coverage_is_unverified`,
`test_gap_keeps_dates_times_and_neighbours`.
Together they prove that length alone cannot produce a PASS.

## Two independent answers

**(a) Structural integrity of the raw data:** PASS. 566 files, 0 SHA-256 mismatch,
0 row-count mismatch, 0 duplicate timestamps, strict ordering, valid OHLCV, identical
BID/ASK timestamp sets, no duplicate timestamp across months.

**(b) Calendar correctness and readiness for charting/backtest:** NOT READY.
1,610 gaps per side, 1,985,236 minutes, have no dated closure evidence. Until those
are certified or the provider calendar is extended back to 2003-05, no final PASS.

## Reproduce

```
python3 scripts/audit_xauusd_m1_calendar_evidence.py
pytest tests/test_xauusd_m1_calendar_evidence.py -q
```

Output: `reports/data_quality/xauusd_m1_calendar_evidence.json`.

No storage change, no release, no backtest, `main` untouched, PR not merged.
