# XAUUSD full-history corrected EMA baseline and M1 gap audit

**Status:** Interim research result; not strategy approval.  
**Coverage:** 2003-05 through 2026-11 (283 complete calendar months).  
**Kaggle kernel:** `kbpl751/xauusd-full-history-corrected-backtest-2003-2026`  
**Report artifact SHA-256:** `5aee6a891b3bdf279a280df90341c04d11e1593b5dac84a3328bb6f7782c62de`

## 1. Source integrity

The full-history runner verified all 566 raw M1 BID/ASK CSV files against the canonical GitHub archive manifest using SHA-256, byte size, row count, and first/last UTC timestamps.

- 283 monthly bundles, 2003-05 through 2026-11.
- 566 raw M1 files; 1,141,732,660 bytes.
- 8,377,771 research-session M1 rows on BID and the same count on ASK.
- BID/ASK timestamps identical after session filtering.
- Kaggle transfer manifest: 697 files; all 566 raw M1 files SHA-256 checked.
- GitHub archive manifest verification: PASS.
- December 2026 partial data is excluded from this full-month run.

The event calendar contains 885 NFP/CPI/FOMC-related events, has zero unresolved source pages, and its CSV SHA-256 was verified. Status is `PASS_WITH_INFERRED_FOMC_TIMES`; inferred FOMC timestamps are explicitly tagged and require sensitivity analysis. BLS coverage has 282 observed reference months out of 283 because October 2025 NFP and CPI were documented as cancelled by BLS, not silently omitted.

## 2. Expected-open M1 gap audit

The current session model counted 8,388,336 expected-open M1 minutes versus 8,377,771 observed minutes: **10,565 expected-open minutes absent across 637 runs**.

This is not equivalent to 10,565 confirmed missing-data minutes. The gap distribution is heavily concentrated before 2016 and includes historical holiday/early-close windows that the generic US-holiday proxy does not fully model.

| Year | Expected-open minutes absent |
|---:|---:|
| 2003 | 2,783 |
| 2004 | 735 |
| 2005 | 400 |
| 2006 | 102 |
| 2007 | 60 |
| 2008 | 22 |
| 2009 | 23 |
| 2010 | 6 |
| 2011 | 61 |
| 2012 | 1,437 |
| 2013 | 1,694 |
| 2014 | 435 |
| 2015 | 2,611 |
| 2016-2024 combined | 196 |

Other diagnostic facts:
- 6,540 minutes occur in full-hour gap blocks.
- 5,839 minutes are in runs longer than 120 minutes.
- 1,665 minutes fall on Sunday 22:00-23:59 UTC open-boundary windows.
- Largest affected months: 2015-12 (2,489), 2013-12 (1,470), 2012-12 (1,384), and 2003-05/06/07/08.
- The 2016-2024 portion is consistent with the previously audited approximately 195-minute 10-year gap count; the additional historical minutes are predominantly pre-2016.

### Calendar correction committed; rebuild still required

Official Dukascopy holiday notices document XAUUSD/XAGUSD special Christmas hours:
- 2012: stop 18:30 GMT on 24 December; resume 23:00 GMT on 25 December.
- 2013: stop 18:30 GMT on 24 December; resume 23:00 GMT on 25 December.
- 2015: Gold/Silver close at 18:30 GMT on 24 December; 25 December is a closure; the same notice states all markets remain closed on 1 January 2016.

Sources:
- https://www.dukascopy.com/europe/russian/about/ournews/holiday-trading-hours-schedule/
- https://www.dukascopy.com/europe/spanish/about/ournews/holiday-trading-hours-schedule-dbl199995
- https://www.dukascopy.com/swiss/english/about/ournews/market-closures-on-christmas-and-new-year

Four exact date-window overrides were added to `data/calendar/xauusd_documented_overrides.json` in commit `72dd2cbd8abe34e23ca470117aae7a0dc029a478`. These overrides have **not yet been validated by a rerun**. The currently running full-history MTF kernel version 1 was launched before this calendar patch and therefore uses the earlier calendar snapshot. Its outputs must not be accepted as final; after it finishes, rebuild with the patched calendar and compare gap counts, incomplete-bar counts, and derived hashes.

The remaining pre-2016 Sunday-open and other gaps must be classified against raw BID/ASK rows and instrument-specific provider schedules. Do not synthesize candles, forward-fill prices, or mark unresolved gaps as scheduled closures without a dated source.

## 3. Corrected full-history EMA baseline

This is a diagnostic comparator, **not an ICT strategy**.

- Signal: M15 EMA20/EMA50 crossover; ATR14 from actual BID M1 high/low.
- Stop: 1.5 ATR; target: 2R.
- Entry: next M1 open; long Ask/Bid, short Bid/Ask; stop-first same-bar rule.
- One open position; maximum two entries per New York day.
- Killzones: London 02:00-05:00 ET and New York AM 07:00-10:00 ET.
- Daily realized-plus-open loss limit: -2R; flatten at 16:00 ET and at scheduled session close.
- NFP/CPI/FOMC blackout: ±15 minutes, with explicit-only and ±30-minute sensitivities.
- Primary spread assumption: zero-spread midpoint, matching the user's stated LiteFinance assumption; source BID/ASK is retained as a sensitivity. Commission is not modeled.

### Primary zero-spread results

| Slippage stress | Trades | Expectancy (R) | Profit factor | Net (R) | Max drawdown (R) |
|---:|---:|---:|---:|---:|---:|
| 0.00 | 3,109 | -0.02805 | 0.95704 | -87.21 | -150.79 |
| 0.05 | 3,118 | -0.07695 | 0.88603 | -239.92 | -262.35 |
| 0.10 | 3,122 | -0.12776 | 0.81721 | -398.88 | -420.58 |
| 0.15 | 3,126 | -0.18040 | 0.75086 | -563.93 | -584.85 |
| 0.20 | 3,129 | -0.21650 | 0.70876 | -677.43 | -697.67 |

At zero slippage, the gap-free subset has 3,107 trades, expectancy -0.02857R, PF 0.95627, net -88.77R, and max drawdown -150.79R. Excluding gap-exposed trades does not turn the baseline profitable.

### Source BID/ASK sensitivity

With the source variable BID/ASK spread preserved once (no double-counting), the base scenario has 3,152 trades, expectancy -0.20960R, PF 0.70830, net -660.67R, and max drawdown -681.67R. At 0.10 price-unit slippage stress, expectancy falls to -0.29403R and PF to 0.61477.

## 4. Interpretation and limitations

1. The EMA baseline does not demonstrate a cost-adjusted edge, even under zero spread. Do not use it for live trading.
2. This result does not reject ICT/price-action setups; those strategy rules have not yet been implemented and tested in this full-history run.
3. The 10,565-minute expected-open gap count must be re-audited after the documented calendar patch. Only 1-2 baseline trades were flagged as gap-exposed, but the session calendar can also affect signal-bar eligibility.
4. Results are R-multiples, not account-equity returns. Contract size, quantity, compounding, and broker commission were not modeled.
5. Slippage stresses are explicit absolute-price scenarios, not broker-calibrated execution estimates.
6. Inferred FOMC timestamps are not equivalent to explicit release times; emergency unscheduled FOMC announcements are not exhaustively listed.

## 5. Current reproducibility state

- Canonical raw archive remains `data/output/xauusd_all/`; raw CSVs were not changed.
- Corrected QA runner, EMA engine, and event-blackout script were synchronized to the Deepnote execution versions and content-compared byte-for-byte.
- Event CSV and metadata are stored under `data/calendar/`.
- GitHub Actions has not been verified green: earlier workflow jobs had no runner assigned and no steps/logs. Do not describe CI as passing.
- Full-history MTF build kernel version 1 was saved and started, but at the latest poll it was still RUNNING with no output files. Its result is pending.
- No merge to `main` was performed.


## 6. Integrity-test execution notes

- Added `tests/test_full_history_calendar_and_event_integrity.py` in commit `875dd977dfdf448bfc4c95ba50a69cbc2d76af7c`.
- All three test functions in that file were executed directly in the Deepnote project using Python's `runpy` (without installing packages): archive manifest structure, event-calendar SHA/coverage, and all four documented closure windows. Result: **3/3 PASS**.
- `pytest` itself is not installed in the Deepnote environment; no package was installed. The test functions were called directly instead.
- GitHub Actions push and pull-request runs #820 and #821 both ended in failure. Their job records had no step details, and the log download returned BlobNotFound/404. This is not evidence that the new tests failed, but it also is not a green CI result. CI remains **UNVERIFIED**.
- The full-history MTF kernel version 1 was last confirmed RUNNING with no output files. A subsequent status poll was rate-limited, so no later completion is claimed.


## 7. ICT research code prepared

- Added `qa/scripts/backtest_xauusd_ict_research.py` with nine fixed ICT-inspired candidates and no parameter optimization in the first pass.
- Added per-signal structural stop support to the execution engine. A valid structural stop is measured from actual next-M1 entry price and clamped to 0.5-2.0 ATR; missing or wrong-side stops use the existing ATR fallback. The EMA baseline has no `stop_price` column and therefore retains its previous 1.5 ATR behavior.
- The ICT runner compiles successfully in Deepnote. Its five synthetic tests (FVG retest, liquidity sweep, sweep-to-MSS, OB retest, and complete-M15/no-fill behavior) all passed: **5/5 PASS**.
- The full-history integrity test file now contains five functions, including structural-stop and simulator-integration checks. The original three archive/calendar/event checks were previously executed directly; a new run of all five after the stop-engine extension was rate-limited and remains pending.
- No full-history ICT trades or performance claims are reported yet. The 283-month run must follow the calendar/MTF certification.

- The synthetic ICT suite was extended to cover same-direction MSS/retest combination logic and H1 bias alignment. The complete seven-test suite now passes directly in Deepnote: **7/7 PASS**. It validates signal timing and no-lookahead rules on synthetic data only; it is not a full-history profitability result.


## 8. Expanded test verification

- `tests/test_full_history_calendar_and_event_integrity.py`: **5/5 direct test functions PASS** in Deepnote, including canonical 283-month manifest structure, event-calendar hash/BLS coverage, the four documented holiday windows, 0.5-2 ATR structural-stop bounds, and end-to-end simulator use of signal stop prices with ATR fallback.
- `tests/test_ict_signal_generation.py`: **7/7 direct synthetic tests PASS** in Deepnote, including FVG retest timing, liquidity sweep, post-sweep MSS, OB retest, combination timing, completed-H1 bias, and dropping partial M15 bars without filling.
- The ICT research runner passes `py_compile`.
- Tests were executed by directly calling their test functions with Python `runpy`; `pytest` is not installed in Deepnote and no package was installed. GitHub Actions remains unverified because jobs had no steps/logs.


## 9. Research protocol and next-run preparation

- Added `docs/XAUUSD_ICT_RESEARCH_PROTOCOL.md` to freeze the v1 signal definitions, execution assumptions, splits, and approval gates before full-history strategy execution.
- Updated the MTF build block to audit the raw BID/ASK timestamps around the four 2012-2015 holiday overrides, verify each closure is excluded from expected-open minutes, and record the last raw row before and first raw row after each window in the output manifest.
- Prepared three Kaggle executions using the updated project files: MTF rebuild v2, EMA baseline rerun with corrected calendar, and the 9-candidate ICT run. All outer kernel scripts and embedded run-source strings pass AST syntax checks.
- The currently running MTF version 1 predates the holiday patch and is not final. It remains RUNNING with no output files at the latest status poll. The prepared v2, baseline v2, and ICT kernels have not been started to avoid competing for the single available Kaggle session.


## 10. MTF build v1 failure and corrected rebuild

- The first MTF kernel verified all 566 raw M1 files and generated the full set of 3,964 Parquet outputs plus its builder manifest (283 months; seven timeframes; BID/ASK).
- It then failed in the final pair-validation step because the validator constructed the ASK filename with incorrect string slicing (`[:-9]`). This was a validator bug; it does not indicate a raw-data or Parquet-generation failure.
- Kaggle rejected the failed kernel as a `kernelDataSources` input, so the derived outputs could not be safely reused in a post-processing kernel.
- Corrected the pair mapping to `file.replace("_BID.parquet", "_ASK.parquet")` and restarted a clean full build from the existing raw Kaggle dataset, with the four documented calendar closures and raw boundary audit included.
- Corrected rebuild kernel: `kbpl751/xauusd-mtf-full-history-calendar-fix-v2` (Kaggle URL: https://www.kaggle.com/code/kbpl751/xauusd-mtf-full-history-calendar-fix-v2). Latest status poll: RUNNING; no output files yet. No raw files were re-downloaded.


## 11. BID/ASK pairing regression guard

- Added `bid_to_ask_filename()` to `scripts/build_xauusd_timeframes_flat.py`; it validates the BID suffix and returns the exact ASK partner without brittle fixed-length slicing.
- Added a regression test for M5 and MN1 filenames plus rejection of an ASK filename passed as BID input.
- Synced the updated builder and test file into Deepnote and executed the full-history integrity test functions: **6/6 PASS**.
- The corrected full-history MTF Kaggle kernel remains RUNNING; the latest status poll returned no output files yet.


## Corrected-calendar full-history EMA rerun — 2026-12-12

**Execution status:** `COMPLETED_R_MULTIPLE_BASELINE_WITH_GAPS_QUARANTINED` (Kaggle kernel session `COMPLETE`). This is a diagnostic EMA comparator only; it is not an ICT result and does not establish or reject an ICT edge.

### Provenance and input verification
- Research interval: `2003-05-05 00:01 UTC` through `2026-12-01 00:00 UTC` exclusive; 283 complete calendar months (May 2003–November 2026).
- Raw inputs: 566 M1 BID/ASK CSVs, 1,141,736,660 bytes. Kaggle transfer-manifest verification and GitHub source-manifest verification both returned `PASS`; all 566 files were SHA-256 checked against the source manifest, including size, row count, and first/last timestamp.
- GitHub source-manifest SHA-256: `931116e97e9efc6c051fcafdc77d02f51850ef7571fe09950d5e0fae023f430c`.
- Event calendar: 885 events; status `PASS_WITH_INFERRED_FOMC_TIMES`. FOMC times include inferred timestamps and therefore remain a documented sensitivity/limitation. Event CSV SHA-256: `a752ae8e10e4c347eb9fee148076be90977da281c8d9464ce3038d41e53f5e12`.

### Main 15-minute EMA results
| Execution scenario | Trades | Expectancy (R/trade) | Profit factor | Net R | Max drawdown (R) | Gap-exposed trades / missing minutes |
|---|---:|---:|---:|---:|---:|---:|
| Zero-spread midpoint, no added slippage | 3,109 | -0.02805 | 0.95704 | -87.21 | -150.79 | 2 / 247 |
| Source BID/ASK, no added slippage | 3,152 | -0.20960 | 0.70830 | -660.67 | -681.67 | 1 / 67 |

### Cost and event-window sensitivity
- Zero-spread midpoint slippage: expectancy declined from `-0.07695R` at 0.05 price units to `-0.12776R` at 0.10, `-0.18040R` at 0.15, and `-0.21650R` at 0.20. Corresponding profit factors were 0.88603, 0.81721, 0.75086, and 0.70876.
- Source BID/ASK slippage: expectancy was `-0.25198R` at 0.05, `-0.29403R` at 0.10, `-0.33661R` at 0.15, and `-0.37866R` at 0.20. Corresponding profit factors were 0.65967, 0.61477, 0.57209, and 0.53174.
- A 30-minute event blackout with 0.10 slippage produced 3,083 trades, expectancy `-0.13106R`, PF 0.81303, net -404.06R, and max drawdown -425.75R.
- Gap-exposed trades are separately identified; no missing candles were synthesized or forward-filled. Gap-free metrics are present in the machine-readable report.

### Output artifacts and integrity
- Machine-readable report: `xauusd_full_history_2003-05_to_2026-11_corrected_ema_baseline.json` — 320,837 bytes; SHA-256 `5aee6a891b3bdf279a280df90341c04d11e1593b5dac84a3328bb6f7782c62de`.
- Zero-spread base trade ledger: 848,923 bytes; SHA-256 `43cc0b68fe32eca9f524e2c4c785000d2254fbb374ea858bb76113d6d253027a`.
- Source BID/ASK base trade ledger: 833,360 bytes; SHA-256 `50448d6b12cadb4fa2a08d5990df46dd1e1f8437d25b642189cee97894764d18`.
- Zero-spread 0.10 slippage ledger: 864,375 bytes; SHA-256 `4a56a37b36d0521da791ef2a9f4433d06232c27139700a321f02af5b615cc04e`.
- Zero-spread 0.20 slippage ledger: 863,756 bytes; SHA-256 `4caede1864c7664e35c80aa902dda3ff5929578b57db1ce261754ff937a30023`.

### Interpretation and remaining gates
The EMA baseline remains negative under the user's zero-spread assumption and is substantially worse under the source BID/ASK quote stream; added slippage worsens both. This is useful as a control and execution-cost diagnostic only. It is not evidence about the nine pre-registered ICT candidates. Bootstrap confidence intervals, DSR, PBO, WFE, 1R/3R targets, and the full ICT candidate run remain required before any strategy approval. The corrected-calendar MTF build was still `RUNNING` with no output files at the latest poll; it has not been accepted as complete.
