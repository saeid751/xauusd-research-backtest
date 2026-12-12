# XAUUSD candle-gap repair implementation QA — 2026-12-12

## Scope

Implementation and regression verification only. The 283-month live raw archive has not yet been re-audited successfully, so this report does not certify the data.

## Branch and review

- Branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`
- Draft PR: https://github.com/saeid751/xauusd-research-backtest/pull/23
- Base: `research/xauusd-backtest-ready-audit-2026-12-11` (the PR #22 head), not `main`.
- No merge to `main`, raw-data overwrite, deletion, or bulk re-download.

## Code changes

- `scripts/build_xauusd_timeframes_flat.py`: adds `audit_expected_open_m1_gaps`; stores every missing expected-open M1 run by month and side in the MTF manifest; reports total missing expected-open minutes per side; returns `BLOCKED_UNCLASSIFIED_SOURCE_GAPS` if any remain. Incomplete archive-edge bins remain flagged and excluded; no candles are fabricated.
- `scripts/audit_xauusd_raw_m1_gaps.py`: read-only 283-month BID/ASK auditor; checks missing expected-open M1 minutes, BID/ASK timestamp parity, and (when `--manifest` is supplied) raw-file SHA-256, byte size, row count and first/last timestamp against the canonical archive manifest. It uses the same 2003-05-05 00:01 UTC archive boundary.
- `scripts/download_xauusd.py`: validates new provider CSVs structurally, rejects zero-volume non-flat candles, and enforces the pinned `-fl` contract: at least 99.5% expected-open M1 coverage and no missing expected-open run longer than 10 minutes. Quiet minutes should be represented by flat/zero-volume rows; missing rows block new publication.
- `scripts/package_xauusd_month.py` and `scripts/validate_existing_data.py`: require exact BID/ASK timestamp parity; even one unmatched timestamp blocks monthly publishing/strict certification. Both reject zero-volume non-flat candles; the strict validator reports zero-volume and invalid-volume counts per side.
- `scripts/build_xauusd_timeframes_flat.py` and the raw auditor label absent M1 rows as `UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR` until the session calendar is verified. The raw auditor also counts zero-volume flat candles by side and blocks malformed zero-volume/non-flat rows. MTF completeness remains conservative; no candles are synthesized.
- `tests/`: adds regression coverage for source-gap grouping, side-only mismatches, manifest integrity checks, strict expected-open coverage rejection for new downloads, and fail-closed MTF status.
- `docs/FREEBUFF_XAUUSD_CANDLE_GAP_REPAIR_HANDOFF_FA.md`: exact Freebuff execution steps and evidence requirements.

## Local execution evidence

- Deepnote project: `XAUUSD Research & Backtest`, notebook `0c781546d1af4f098456f3ef6db2af61`.
- Latest exact-branch rerun: `16f10a7a-56c1-4ae8-b138-e2d71d8f9b49`; block: `7061ff655f4046ffa9672bfc03be4f27`.
- Python compile: all five affected scripts PASS.
- Unit tests: 10 MTF builder + 5 raw-gap auditor + 17 extraction + 22 session-calendar + 8 monthly-package + 3 strict-validator = **65/65 PASS**.
- Tests were run against source files fetched from this exact branch; temporary test fixtures only; no real market files were modified.

## GitHub Actions

- Latest extraction workflow run `48913522515` failed with both Python jobs showing `steps: null` and `logs_url: null`; the job-log endpoint returns `404 BlobNotFound`, and the artifact inventory is empty. No GitHub Actions test assertion or runner output is available; CI is unverified, not green.
- No test assertion, runner log, job steps, or diagnostic artifact was provided by GitHub Actions. CI is therefore UNVERIFIED; the failure cannot be attributed to a code assertion. Do not report CI as green.

## Live archive audit status

- The existing Kaggle raw archive dataset was selected as the sole input; no new dataset version or archive download was created.
- A read-only audit kernel was saved as `kbpl751/xauusd-raw-m1-expected-open-gap-audit-2003-2026` (version 1).
- Version 1 initially reached `ERROR` and produced no output files. The bootstrap cell generator was corrected after inspection; it had emitted literal backslash-n sequences instead of actual line breaks in the notebook cell source.
- Kaggle version 2 completed and its report was retrieved. It verified all 283 months, zero missing source files, zero manifest-integrity failures, and exact BID/ASK parity, but its first-month expected calendar incorrectly included dates before the known archive start. That inflated its gap count to 8,165 per side. The implementation was corrected to clip the first month at 2003-05-05 00:01 UTC.
- Kaggle version 3 completed successfully against the same already-mounted dataset; no archive re-download or dataset re-upload occurred. Full report: `xauusd_raw_m1_gap_audit_2003-05_2026-11.json`; summary SHA-256: `2dd2e06c8cd46f870e57a0ef52a3d98ebd1327b918e5bdaa4b457d336145f9a7`.
- Raw archive checks: **283/283 months**, **0 missing BID/ASK files**, **0 manifest integrity failures** across SHA-256/size/row-count/first-last timestamp, and **0 BID/ASK unmatched timestamps**.
- Expected-open M1 gaps remain: **5,404 minutes BID + 5,404 minutes ASK = 10,808 side-minutes**, in **630 runs per side**. BID and ASK missing timestamps are identical. Audit status is `BLOCKED`, not certified.
- Concentration: 2003=2,783 minutes/side; 2004=735; 2005=400 (3,918, or 72.5%, in 2003-2005). Further years: 2006=102; 2007=60; 2008=22; 2009=23; 2010=6; 2011=61; 2012=115; 2013=344; 2014=435; 2015=122; 2016=1; 2017=20; 2018=33; 2019=84; 2020=1; 2023=1; 2024=56.
- Largest unclassified runs per side: 2003-08-04 16:14-21:00 UTC (286m); 2013-11-29 18:43-22:00 UTC (197m); 2014-12-24 18:45-22:00 UTC (195m); multiple 120m Sunday-open intervals. These are currently `UNCLASSIFIED_EXPECTED_OPEN_SOURCE_GAP`, not proven provider omissions: the pre-2016 schedule is partly a generic proxy and an empty M1 minute may mean no tick rather than a missing source response.
- Review of Dukascopy's official JForex documentation: Gold (XAU) is currently listed with an 18:00–17:00 America/New_York session; its candle-formation guide says M1 is not shifted by session alignment. The API documentation exposes tick retrieval over exact time intervals. These pages do not establish that the same hours applied in 2003-2015: [Trading Sessions](https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions), [Candle Formation](https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions-logic), [History ticks](https://wiki.dukascopy.com/en/development/strategy-api/historical-data/history-ticks).
- The repository's canonical downloader explicitly uses Dukascopy `-fl`, and DATA_POLICY.md states that flat/zero-volume candles are not silently omitted. Therefore expected-open minutes without M1 rows are candidate source omissions or calendar errors; they must not be presumed no-tick minutes. The 99.5% / 10-minute hard gate is retained for new extraction.
- A read-only sample scan of the existing Kaggle archive (no download) inspected BID and ASK for three largest example gaps. Source-month counts: 2003-08 = 35,920 rows/side, 22,093 zero-volume rows/side; 2013-11 = 35,143 rows/side, 6,835 zero-volume rows/side; 2014-12 = 37,965 rows/side, 7,871 zero-volume rows/side. Zero-volume rows exist in all three months, confirming that the `-fl` archive contains flat, zero-volume rows for many quiet minutes. Therefore an absent scheduled-open row is a candidate source gap or a session-calendar error; do not assume it is simply a no-tick minute.
- 2003-08-04: both sides have rows through 16:13 UTC, then a 286-minute candidate gap through 21:00 UTC. The August files contain 35,920 rows/side, including 22,093 zero-volume flat candles/side; all sampled zero-volume rows in this month are flat. This is a weekday mid-session interval and remains the strongest suspected source interruption; no calendar override is justified. The immutable source hashes from the manifest are BID `7f07aa7a947c9fd5a586ecfb0d50ba3a735a09e90647372f98bd8c6f9ec1982a` and ASK `32c57b438867470f5670dbed11e357e8dd82ad35a330027d57c11a47b260355c`.
- 2013-11-29: both sides' last observed row is 18:42 UTC; the following candidate gap begins 18:43 UTC and ends at the normal 22:00 UTC Friday close. This is the day after Thanksgiving; early close is plausible, but the exact Dukascopy/Gold cutoff is not yet confirmed, so no override has been added.
- 2014-12-24: both sides' last observed row is 18:44 UTC; the candidate gap begins 18:45 UTC and runs to 22:00 UTC. This aligns with a 13:45 ET Christmas-Eve cutoff, but the archive scan has not yet verified the subsequent reopen and no dated Dukascopy source was located; keep it unclassified pending that check.
- Kaggle diagnostic kernel `kbpl751/xauusd-m1-gap-sample-diagnostics-2003-2014` version 2 completed; output `diagnostic_summary.json` was retrieved and inspected. Version 3, which also inspects the reopen windows, has been saved and its session is still running.
- Two archive-derived exact-year closure overrides were added after checking both raw sides and the following session: 2013-11-29 last BID/ASK minute 18:42 UTC, next session 2013-12-01 23:00 UTC; 2014-12-24 last BID/ASK minute 18:44 UTC, next session 2014-12-25 23:00 UTC. These exact dates are documented in `data/calendar/xauusd_documented_overrides.json`; they are not extrapolated to other years.
- A new full-history Kaggle raw M1 audit v4 is running against the same mounted dataset, with the updated 2013/2014 overrides and zero-volume integrity checks. It does not re-download or rewrite raw files. The previous v3 audit remains the last complete manifest-hash verification (283/283 months, 0 file-integrity failures, 0 BID/ASK timestamp mismatches).
- Dukascopy tick endpoint probe from Kaggle (`enableInternet=true`) failed DNS resolution for `datafeed.dukascopy.com`; no re-download/recovery of the suspected 2003-08-04 286-minute gap was possible. No raw file was modified.
- No candle was synthesized and no raw source file changed. Historical recovery and MTF rebuild remain pending.

## Next required action

1. Establish historical XAUUSD expected-session hours for 2003-2015 from dated Dukascopy/instrument-specific evidence; do not extend the modern schedule backward by assumption.
2. For the 10,808 side-minutes, distinguish confirmed provider omissions from documented historical closures/calendar errors. Because `-fl` requests flat candles, do not classify a missing scheduled-open minute as a normal no-tick minute without contrary provider evidence. Keep unproven intervals unclassified.
3. Only after evidence is sufficient, request/perform narrowly scoped recovery for confirmed omissions; no full-history download and no synthetic candles.
4. Re-run the raw audit and retain exact BID/ASK parity plus manifest integrity.
5. Rebuild all seven timeframes and certify the chart-ready archive only when the documented data policy is satisfied.

Strategy/ICT testing remains out of scope until the data gate passes.
