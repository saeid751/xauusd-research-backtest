# XAUUSD Calendar Change Explanation (PR #23)

Branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`
Base comparison: `research/xauusd-backtest-ready-audit-2026-12-11` (FETCH_HEAD `14505d0`)

## 1. Scope and method

This report compares two files against the PR base branch:

```bash
git diff research/xauusd-backtest-ready-audit-2026-12-11...HEAD -- \
  market_sessions.py \
  data/calendar/xauusd_documented_overrides.json
```

The diff was run on the checked-out PR branch. No raw data was modified.

## 2. `market_sessions.py`

**Result: identical between the base branch and HEAD.** `git diff` produced no changes for this file; `diff` of the two versions returned no output.

Conclusion: no line in `market_sessions.py` changed between the base branch and HEAD. The change in missing-minute and run counts (11,149 / 640 -> 4,952 / 627) is **not** caused by edits to `market_sessions.py`. It comes from two other sources:

1. `scripts/build_xauusd_timeframes_flat.py` gained `ARCHIVE_M1_START_UTC = 2003-05-05T00:01:00Z` and `expected_session_calendar()`, which clips expected-open minutes to real archive coverage. Expected-open minutes are now counted only inside coverage starting at `2003-05-05T00:01:00Z`. This removes all pre-coverage expected minutes that the older code counted.
2. `scripts/audit_xauusd_m1_calendar_evidence.py` counts expected-open minutes per month only inside the real coverage window (`coverage_start_utc` .. `coverage_end_utc`), via `expected_minutes_for_month()`.

## 3. `data/calendar/xauusd_documented_overrides.json`

Change: +32 lines. Close entries: 13 -> 15. Total entries: 18 -> 20. The 4 `truncate_provider_break` and 1 `boundary_print` entries are unchanged.

### 3.1 The two new `type=close` entries (added in commit `bd0fde1`)

| id | start_utc | end_utc | evidence basis |
|---|---|---|---|
| `dukascopy-xauusd-thanksgiving-2013-friday-early-close` | 2013-11-29T18:43:00Z | 2013-12-01T23:00:00Z | Archive-derived. BID and ASK both end at 2013-11-29T18:42:00Z; next session opens 2013-12-01T23:00:00Z. Verified by file SHA-256 (BID `5499cbe...`, ASK `fab7d9b...`; next-month BID `b297e25...`, ASK `714af4c...`). |
| `dukascopy-xauusd-christmas-eve-2014` | 2014-12-24T18:45:00Z | 2014-12-25T23:00:00Z | Archive-derived. BID and ASK both end at 2014-12-24T18:44:00Z; next session opens 2014-12-25T23:00:00Z. Verified by file SHA-256 (BID `3f47692...`, ASK `6f01242...`). |

Both are per-year, per-date, XAUUSD-specific closures with dated archive evidence. Neither extrapolates to other years.

### 3.2 All 15 `type=close` entries

1. `cme-christmas-2016-observed` — 2016-12-25T23:00:00Z -> 2016-12-26T23:00:00Z
2. `cme-new-year-2017-observed` — 2017-01-01T23:00:00Z -> 2017-01-02T23:00:00Z
3. `cme-christmas-2017-observed` — 2017-12-24T23:00:00Z -> 2017-12-25T23:00:00Z
4. `cme-new-year-2018-observed` — 2017-12-31T23:00:00Z -> 2018-01-01T00:00:00Z
5. `cme-new-year-eve-2018` — 2018-12-31T23:00:00Z -> 2019-01-01T00:00:00Z
6. `cme-thanksgiving-friday-2021` — 2021-11-26T18:45:00Z -> 2021-11-26T21:00:00Z
7. `dukascopy-xauusd-thanksgiving-2014-friday-early-close` — 2014-11-28T18:45:00Z -> 2014-11-30T23:00:00Z
8. `dukascopy-thanksgiving-2015` — 2015-11-27T18:45:00Z -> 2015-11-29T23:00:00Z
9. `dukascopy-xauusd-thanksgiving-2016-friday-early-close` — 2016-11-25T18:45:00Z -> 2016-11-27T23:00:00Z
10. `dukascopy-xauusd-christmas-2012` — 2012-12-24T18:30:00Z -> 2012-12-25T23:00:00Z
11. `dukascopy-xauusd-christmas-2013` — 2013-12-24T18:30:00Z -> 2013-12-25T23:00:00Z
12. `dukascopy-xauusd-christmas-2015` — 2015-12-24T18:30:00Z -> 2015-12-25T23:00:00Z
13. `dukascopy-xauusd-new-year-2016` — 2015-12-31T23:00:00Z -> 2016-01-01T23:00:00Z
14. `dukascopy-xauusd-thanksgiving-2013-friday-early-close` — 2013-11-29T18:43:00Z -> 2013-12-01T23:00:00Z (new)
15. `dukascopy-xauusd-christmas-eve-2014` — 2014-12-24T18:45:00Z -> 2014-12-25T23:00:00Z (new)

### 3.3 Difference from the 3-entry base version

The earliest version of the overrides file (commit `b70ba18`) had 6 close entries. The base research branch (`research/xauusd-backtest-ready-audit-2026-12-11`) has 13. HEAD has 15. The two additions on this branch are both archive-derived, exact-year closures with SHA-256 evidence. Neither uses a generic US holiday list or weekday/length heuristic.

### 3.4 Effect on 4,952 minutes / 627 runs

The 4,952 expected-open missing minutes and 627 runs are computed by `missing_session_runs()` in `scripts/audit_xauusd_m1_calendar_evidence.py`. They count expected-open M1 minutes (from `session_open_minute_series` with closures applied) that are absent from the archive, clipped to real coverage. The 15 documented closures reduce the expected-open set for their windows, converting what would otherwise be UNVERIFIED gaps into CLOSED_VERIFIED gaps. The 2 new closures account for the 2013 Thanksgiving (Nov 29 18:43 -> Dec 1 23:00) and 2014 Christmas Eve (Dec 24 18:45 -> Dec 25 23:00) windows.

The verified total is 57,290 minutes across 27 verified runs (BID and ASK identical). The remaining 1,977,900 minutes in 1,605 runs per side have no dated closure evidence and remain UNVERIFIED.

## 4. What is NOT closure evidence

`data/calendar/us_high_impact_events_2003-05-01_2026-11-30.json` (news release times) is **not** closure evidence. An economic news release time is not a market closure. It is used only for blackout logic, not for gap classification. Gap classification uses only dated provider calendar entries (`dukascopy_xauusd_breaks_*.json`) and documented overrides of type `close`.

## 5. December 2026

December 2026 is PARTIAL and outside the verified range. Archive coverage ends 2026-11-30T23:59:00Z. No certification claim is made for December 2026.

## 6. Result

- Raw structural integrity: see `reports/data_quality/xauusd_raw_archive_integrity.json` (blocked — see section 7).
- Calendar / backtest readiness: NOT READY. 1,605 UNVERIFIED gaps per side (1,977,900 minutes) remain without dated closure evidence. Calendar evidence starts 2012-12-24, so earlier gaps cannot be verified.

## 7. Provenance script status

`scripts/verify_xauusd_archive_provenance.py` was created per specification and run against `data/output/xauusd_all/` (manifest SHA-256 `931116e97e9efc6c051fcafdc77d02f51850ef7571fe09950d5e0fae023f430c`). The run is BLOCKED: the underlying read-only audit (`scripts/audit_xauusd_raw_m1_gaps.py` -> `read_month`) raises on `XAUUSD_2015-07_M1_BID.csv` and `XAUUSD_2015-07_M1_ASK.csv`: 17 zero-volume candles are not flat (OHLC varies while volume is 0) in the window 2015-07-20T09:16:00Z .. 2015-07-20T09:32:00Z, on both BID and ASK. This is the only file pair in the 566-file archive with this condition (full scan of all CSVs confirmed 2 of 566). Raw data was not modified. The strict zero-volume-flat policy (tested in `tests/test_audit_xauusd_raw_m1_gaps.py::test_zero_volume_nonflat_candle_blocks_raw_audit`) is preserved. This is a data-quality blocker, not a SHA mismatch. The JSON report was not produced.
EOF
echo "written"