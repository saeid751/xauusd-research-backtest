# Backtest readiness audit — 2026-12-11

## Scope and evidence

This is an interim readiness audit. It does not certify the ICT research pipeline or claim a tradable edge.

The raw Kaggle archive was independently verified earlier in this project:
- 283 complete monthly M1 BID/ASK pairs, 2003-05 through 2026-11.
- 697 expected remote files; exact byte totals; no missing, extra, or size-mismatched files.
- Full SHA-256 verification: 697/697 matched.
- December 2026 partial data is separate and quarantined; it is not part of the 283-month research sample.

The archive is therefore a valid source input. Derived data and backtest methodology still need separate gates.

## Confirmed derived-timeframe findings

The existing Kaggle inline builder produced 12 combined CSVs (M5, M15, H1, H4, D1, W1 for BID and ASK):
- 4,840,912 total bars.
- 6,758 bars flagged incomplete.
- Files were written under `/kaggle/working/xauusd_all_history_tf/` and appeared in the Kaggle notebook output.
- The manifest status was `BUILD_PASS_WITH_INCOMPLETE_BARS`, but the final console marker printed a generic `PASS`; the generic marker must not be interpreted as all bars complete.
- The inline build omitted MN1.
- Its `incomplete_bars.csv` combines non-weekly rows with weekly rows that have two additional columns (`ts_first`, `ts_last`). The output therefore has inconsistent row widths and is not a valid rectangular CSV. The derived OHLC timeframe files themselves were separately schema-checked, ordered, geometry-checked and hashed; this is a defect in the diagnostic export.
- The current inline bars use UTC boundaries: M5/M15/H1/H4 are UTC anchored, D1 is UTC calendar day, W1 is Monday 00:00 UTC. These definitions must be stated when using the bars. For ICT daily/weekly levels, NY-rollover alternatives may be needed; do not silently treat UTC D1/W1 as NY-session candles.

## Canonical builder hardening

The repository's memory-bounded `scripts/build_xauusd_timeframes_flat.py` previously marked a build `PASS` whenever source files existed and no processing exception occurred, even if some output bars were incomplete. This status was too permissive.

The readiness branch now:
- reports `PASS_WITH_INCOMPLETE_BARS` when a successful build contains incomplete bars;
- blocks a build with no complete bars;
- records total complete/incomplete counts, ratio, and UTC timeframe anchors;
- provides `load_complete_bars()`, which only returns `is_complete=true` bars and validates their OHLC and source/expected counts;
- requires incomplete bars to remain diagnostic-only; no forward-fill or synthetic candles.

Incomplete bars must be excluded from indicators, signals, entries and exits. A `PASS_WITH_INCOMPLETE_BARS` build is not by itself a complete backtest certification.

## Session-calendar caveat

The full-history session-calendar audit found 11,149 M1 minutes absent from the modelled expected-open calendar (about 0.133% of 8,388,921 expected minutes). Some observed gaps align with historical early holiday closes that the pre-provider proxy does not fully model; others may be genuine archive gaps. No missing price is synthesized.

The current gap report can classify an entire multi-day gap as unclassified when only a short early-close segment is outside the closure model. Therefore its whole-gap classification must not be mistaken for a minute-level count of unexpected missing data. A minute-level missing-expected-open list and documented closure review are still required before full data certification.

## Thanksgiving early-close and boundary-print audit

The raw M1 archive was inspected directly in Kaggle for both BID and ASK around the Thanksgiving Friday close and Sunday reopen:
- 2014-11-28: last observed M1 timestamp 18:44 UTC on both sides; no 18:45 row.
- 2015-11-27: an M1 row exists at 18:45 UTC on both sides, but this timestamp is exactly the official CME Globex Energy/Metals early-close boundary (13:45 ET / 18:45 UTC). Dukascopy candle timestamps denote bar start, so this is a close-boundary print, not a full open minute; it is retained in immutable raw data but excluded from expected-open bars and signals.
- 2016-11-25: last observed M1 timestamp 18:44 UTC on both sides; no 18:45 row.
- All three Sundays show zero-volume/flat rows before the active session; the first active minute resumes at 23:00 UTC (18:00 ET).

The calendar branch now documents the three year-specific close windows and the 2015 boundary print. It adds `is_documented_boundary_print_minute()` and `last_expected_open_minute_mask()`. The expanded session-calendar regression suite passed 25 QA tests plus 22 root session tests in Deepnote, including all three Thanksgiving dates and the 2015 boundary-print exclusion. The latter identifies the final expected open M1 bar before a scheduled closure so the simulator can flatten at that bar's close, rather than carry a position across an early close until the next session. The 2015 boundary print remains available in raw audit data but is excluded from resampling and trading.

CME's official 2015 Globex Thanksgiving schedule lists the Energy/Metals early close at 12:45 CT / 13:45 ET / 18:45 UTC: https://www.cmegroup.com/tools-information/holiday-calendar/files/2015-thanksgiving-holiday-schedule.pdf

## News-calendar defects found and corrected in this branch

The previous event-calendar implementation had two material problems:
- FOMC statement-time inference treated the year 2013 as a blanket cutoff and treated SEP meetings from 2007 onward as 12:30 ET. The actual regimes differ: pre-March-2013 statements were typically 14:15 ET; 2011-2012 SEP/press-conference meetings used 12:30 ET statements and separate SEP/press-conference events; from the March 2013 meeting statements/SEP were at 14:00 ET and press conferences at 14:30 ET. Press conferences became regular after every meeting from March 2018.
- The HTML text parser split BLS table rows at whitespace between cells, so the date/time and event name could be separated and valid NFP/CPI rows omitted.

The readiness branch now models the historical FOMC regimes, adds separate SEP/press-conference events where applicable, fixes BLS table-row normalization, and records inferred times as inferred rather than explicit. Unscheduled emergency FOMC announcements are still not exhaustively enumerated; this is explicitly recorded as a limitation.

Official timing references:
- Federal Reserve FEDS Note (2011-2013 statement/SEP/press-conference timing): https://www.federalreserve.gov/econres/notes/feds-notes/questions-and-answers-the-information-content-of-the-post-fomc-meeting-press-conference-20211012.html
- Federal Reserve, March 13, 2013 timing change: https://www.federalreserve.gov/newsevents/pressreleases/monetary20130313a.htm
- Federal Reserve, 2011 press-briefing schedule: https://www.federalreserve.gov/newsevents/pressreleases/monetary20110324a.htm

## Still-open gates before ICT backtests

1. Session-calendar regression tests now pass (25 QA + 22 root tests). Re-run the revised timeframe-builder, backtest execution, event-blackout and event-calendar suites after the latest boundary-print/session-close changes.
2. Build the full 2003-05..2026-11 BLS NFP/CPI and FOMC calendar; report event counts, unresolved pages, duplicate events, inferred-time counts, and coverage by year. Do not silently accept unresolved pages.
3. Integrate the ±15-minute event blackout into the actual backtest simulator, not only into a calendar file.
4. Unify the Kaggle backtest with the tested simulator. The recorded EMA baseline did not activate the 16:00 ET forced flatten or daily -2R stop, and it did not include the news blackout. Gap-through stop execution also needs conservative handling. Its existing negative result is a comparator, not a fully configured production baseline.
5. Apply gap-aware execution and publish both the primary gap-free result and a separate all-trades sensitivity result. Do not count trades exposed to unmodelled expected-open gaps as ordinary clean observations.
6. Confirm timeframe anchors for ICT. UTC M5/M15/H1/H4/D1/W1 remain available; NY-rollover H4/D1/W1 should be generated separately before using ICT daily/weekly highs/lows.
7. Verify durable Kaggle notebook outputs and hashes for the canonical derived files. Do not create a new Kaggle Dataset version or re-upload the raw archive without explicit approval.
8. Only after these gates pass, start the preregistered ICT setup tests. The requested full-history run is in-sample; do not label it OOS or claim an independently validated edge.

## Branch policy

All changes in this audit are isolated on `research/backtest-readiness-hardening-v2-2026-12-11`. No changes were made to `main`; no merge was performed.
