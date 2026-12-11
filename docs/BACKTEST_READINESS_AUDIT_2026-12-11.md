# XAUUSD Full-History Backtest Readiness Audit
**Audit date:** 2026-12-11  
**Branch:** `fix/backtest-engine-qa-2026-12-11`  
**Scope:** Existing 283-month XAUUSD M1 archive, derived timeframes, session/gap quality, event calendar, and execution-engine readiness. No raw-data re-download, no new Kaggle dataset version, no main-branch change.

## 1. Raw archive integrity — PASS
- Private Kaggle dataset: `kbpl751/xauusd-historical-archive-20261210`.
- 697 expected files; 1,254,594,690 bytes.
- Full SHA-256 verification: 697/697 files matched; zero missing, extra, size-mismatched, or hash-mismatched files.
- 283 complete M1 months, May 2003 through November 2026. December 2026 partial remains quarantined and is not included.
- Raw BID/ASK files remain immutable.

## 2. Derived timeframes — build PASS, incomplete bars quarantined
Kaggle notebook `kbpl751/xauusd-full-history-research`, kernel version 10, completed with `XAUUSD_FULL_HISTORY_TIMEFRAME_BUILD: PASS`.
- 12 output files: Bid/Ask for M5, M15, H1, H4, D1, W1.
- 4,840,912 output rows across both sides.
- The output manifest records row counts, byte sizes, SHA-256 hashes, complete/incomplete counts, and calendar-module SHA-256.
- The incomplete-bar CSV was independently downloaded and parsed: 6,758 rows, 8 consistent columns; row count reconciles exactly to the manifest.
- No synthetic bars were inserted and no raw data was changed.

Incomplete bars: 6,758 total (3,379 per side): M5 578, M15 611, H1 616, H4 621, D1 622, W1 331 per side.
- 12 rows are first-archive boundary partials (2003-05-05).
- 2 rows are the terminal partial W1 bar (week beginning 2026-11-30).
- 6,744 rows remain unresolved: missing expected-session M1 coverage or calendar-model uncertainty. They remain excluded from signal generation until the calendar/gap audit is complete.

## 3. M1 gap audit — PASS WITH QUARANTINED GAPS
The trimmed full-history M1 gap audit completed successfully using the actual archive range (first source timestamp through last source timestamp), avoiding the earlier pre-archive calendar-window overcount.
- Expected open minutes: 8,388,921.
- Observed in-session M1 minutes: 8,377,772.
- Missing expected-open minutes: 11,149 (about 0.133%).
- Missing runs: 641 across 130 months.
- The gap ledger, monthly summary, and JSON audit report are committed under `reports/quality/`.

Observed patterns include holiday early closes around Thanksgiving/Christmas/New Year, repeated Sunday/Friday boundary gaps in early historical years, and genuine-looking intraday gaps. These cannot all be treated as corrupt data or all be assumed to be scheduled closures. The provider-specific historical-break API request for pre-2018 dates was rate-limited (HTTP 429); no additional historical break schedule was obtained.

### Documented calendar corrections added; re-audit pending
Added explicit Friday Thanksgiving early-close windows:
- 2014: CME Energy/Metals schedule proxy, 13:45 ET.
- 2015 and 2016: Dukascopy official Gold/Silver notices, 18:45 GMT = 13:45 ET; the 2015 final observed 18:45 M1 bar is preserved, so the first absent minute is the override start.
- Existing 2017 override remains unchanged.

Unit tests were added for the three new overrides. The M1 gap audit and timeframe build must be rerun against the updated calendar before their new counts can be accepted. Christmas/New Year and early-historical session discrepancies remain unresolved and must stay quarantined; no speculative calendar changes are allowed.

## 4. Event calendar — implementation under validation
The builder uses official BLS annual schedules for Employment Situation (NFP) and CPI, converts America/New_York release times to UTC with IANA timezone rules, and records source URLs/hashes.
FOMC statements and separate press-conference events are collected from official Federal Reserve historical/current calendar pages. Timing logic:
- Before March 2013, ordinary statement time is 14:15 ET; Jan/Feb 2013 remain 14:15 ET; March 2013 onward is 14:00 ET.
- SEP statement timing changes to 12:30 ET only from 2011; a 2008 SEP meeting remains 14:15 ET.
- Press conferences are separate events when linked by the Fed calendar: 14:15 ET for 2011-2012 (using explicit projection-material release timing where available), 14:30 ET from 2013 onward. Inferred times are explicitly flagged.
- The ±15-minute blackout applies to the event timestamp; it does not invent or shift release times.

Regression tests now cover BLS parsing/DST, FOMC timing regimes, SEP handling, and separate press-conference events. Live calendar generation and its final source/row-count reconciliation are still pending.

## 5. Execution engine — corrections implemented; full regression run pending
The current research branch includes:
- Bid/Ask-aware long and short fills; no spread double-counting.
- M15 ATR computed from OHLC true range, not close-only changes.
- Signal confirmation followed by next-available-M1-open execution.
- Same-bar SL-first resolution and gap-through-stop fill handling.
- Enforced timezone-aware UTC indexes for Bid, Ask, and signal timestamps.
- One open position, maximum two entries per NY day, daily -2R loss stop including open-position risk, and forced 16:00 ET flatten.
- Optional NFP/CPI/FOMC statement and press-conference blackout.
- Reports explicitly disclose that the nominal 0.5% risk field is not a full equity-based position-sizing engine.

The previous focused regression run passed 17 tests before the latest UTC, calendar-override, and FOMC press-conference additions. The expanded suite (engine, blackout, calendar parser, session calendar, and timeframe tests) is staged in the isolated QA workspace; its latest run is still pending. No new historical backtest result is certified from the revised engine yet.

## 6. Remaining gates before ICT backtesting
1. Complete the expanded regression suite and resolve every failure.
2. Generate the BLS/FOMC event calendar; verify date range, duplicate handling, source URLs, inferred-time counts, unresolved pages, and DST conversion.
3. Re-run the M1 gap audit with the new Thanksgiving overrides; review remaining holiday and historical-session gaps and preserve unresolved intervals.
4. Rebuild the 12 timeframe outputs with the updated calendar; verify manifest hashes/counts and keep all incomplete bars excluded.
5. Review the revised simulator on synthetic edge cases and run a corrected full-history EMA comparator with the verified event calendar and gap exclusions. Save its JSON and trade ledger durably to the research branch.
6. Only after these gates pass, start the pre-registered ICT setup tests. The full-history run is in-sample; it must not be described as independent OOS evidence.

No merge to `main`, no new Kaggle dataset version, no raw-data mutation, and no paid action has been performed.
