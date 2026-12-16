# XAUUSD storage and backtest-readiness checkpoint — 2026-12-16

## 1. Canonical raw archive storage

Live GitHub tree and canonical manifest were compared on branch `fix/xauusd-candle-gap-root-cause-2026-12-12`.

- Manifest: 283 full months, 2003-05 through 2026-11.
- Research windows in manifest: 120 months (2016-12..2026-11); 21-month subset (2025-03..2026-11) is not an additional duplicate archive.
- Expected raw side files: 566 (283 BID + 283 ASK).
- GitHub branch raw side files: 566.
- Missing / extra / size-mismatched raw files: 0 / 0 / 0.
- Total raw CSV bytes in GitHub tree: 1,141,732,660.
- Every manifest row has QC=`PASS`.
- December 2026 is explicitly marked PARTIAL and is outside the 283-month canonical archive. Its note records five ASK-only timestamps; it is not included in the full-month count.

This verifies the GitHub branch's file inventory and sizes against the manifest. It is not a new byte-for-byte SHA-256 read-back of all 1.14 GB. The existing full-archive integrity evidence reports zero hash mismatches, while the separate final verifier is still marked BLOCKED by the July-2015 volume-semantics anomaly.

The raw archive remains on the PR/research branch; it has not been merged into `main`. PR #23 remains open/draft/unmerged.

## 2. Full-archive price and volume QA

The existing full-archive v18 report covers 283 months, 10,364,649 BID rows and 10,364,649 ASK rows.

- Price-candle integrity: PASS — no BID/ASK timestamp-pair mismatch months, duplicates/unsorted files, off-minute timestamps, invalid numeric rows, OHLC geometry failures, non-positive prices, negative volumes, or zero/negative spreads.
- Volume semantics: UNRESOLVED — 17 zero-volume/non-flat rows per side in July 2015 (2015-07-20 09:16–09:32 UTC). Raw values are preserved.
- Three 2012 official-calendar/feed conflicts remain unresolved (Good Friday, Christmas Eve, New Year Eve).
- The pre-live-product 2003–2011 session/provenance regime remains unverified.

These blockers prevent full-history archive certification and volume-dependent research certification. The July-2015 and 2012 issues are outside the 2016-2026 strategy research windows.

## 3. Recent source-gap evidence and derived repair

- 2003–2009: 44/44 exact BI5 tick files decoded; zero ticks in the actual missing intervals. 59 expected-open minutes per side are source-confirmed no-tick gaps. No overlay or synthetic candle was inserted. This is outside the 2016-2026 strategy windows.
- 2019-03-10 23:00–23:59 UTC: original March BID/ASK files were read from existing Kaggle shard `kbpl751/xauusd-archive-part-31` and matched their canonical manifest sizes/hashes. The exact Dukascopy tick source reconstructed 60 minutes per side. Builder integration applied 120 supplemental rows and produced complete target M5/M15/H1 BID/ASK bars. This is a derived-data overlay only; raw M1 remains unchanged.
- 2019-03-15/22/29 20:59 UTC: all three one-minute intervals have source tick evidence showing zero ticks. They remain missing expected-open minutes; do not forward-fill or invent candles. The affected derived bars remain incomplete.
- 2024-10-09 23:06–23:59 UTC: 54 missing minutes per side. An earlier BI5 probe found zero ticks in the interval, but the payload was not retained and current re-fetch attempts returned HTTP 503. Keep this gap unverified; no overlay.
- The v18 pre-overlay inventory reported 139 Dev missing minutes per side and 57 Validation missing minutes per side. The 60-minute 2019-03-10 overlay reduces the effective Dev missing count to 79 per side when supplied to the builder; three of those are source-confirmed no-tick Friday boundary minutes. A fresh full-window gap audit after the overlay has not yet been run, so no updated run count is claimed.
- Lockbox 2025-01..2026-11 had zero expected-open missing minutes/runs in the v18 audit.

## 4. Backtest engine readiness

The selected runner is `qa/scripts/backtest_xauusd_flat_range.py`, which imports the corrected QA EMA engine rather than the retired root engine.

Verified source behavior:
- M15 signals use complete 15-minute buckets only (15 observed M1 slots); ATR uses actual Bid M1 high/low extremes.
- Bid/Ask timestamps must align; raw source manifests can be checked.
- No missing candles are synthesized or forward-filled.
- Trades crossing expected-open M1 gaps are flagged and excluded from gap-free metrics.
- Primary execution case is zero-spread midpoint (the stated LiteFinance assumption); source Bid/Ask spread is retained as a sensitivity.
- Event blackout, daily -2R loss limit, 16:00 ET flatten, scheduled session-close flatten, and two-trades-per-day limit are wired into the runner.

Important limitations:
- The runner reports R-multiples only. `risk_fraction=0.005` is not used to size contracts or calculate account-equity returns.
- Commission is not modeled because a broker commission schedule has not been supplied.
- The runner is an EMA baseline comparator, not the final ICT setup research engine.
- The 10Y Dev/Validation windows still have unresolved expected-open gaps; a fresh MTF rebuild and full-window audit after the latest overlay/evidence have not been completed.

### Additional execution bug fixed

The scheduled-session flatten mask previously failed when the final expected-open M1 minute before a closure was missing. That could leave a position open across the weekend. The helper now falls back to the immediately preceding observed minute only for an exact one-minute gap and only when a later session proves the input is not truncated. Regression tests were added.

- Logic commit: `513a459dbda5e901a8ff0ff2e75c0f9cb2b53931`
- Test commit: `f475e74154f5a5188a29c4f4891370ecc7fa2f65`
- Docstring clarification: `748e05d9f3babb88b864a75ba4e7524c9af77f88`
- Focused isolated algorithm cases: 5/5 PASS.
- Repository test module/full suite: pending execution. Deepnote returned rate-limit errors; GitHub Actions runs for the patch head failed before runner allocation and executed no test steps.

## 5. Current gate

- GitHub raw archive inventory: **PASS** (566/566 expected names, sizes match, no extras).
- Full-archive price-candle QA: **PASS** under the existing v18 report.
- Full archive/session/volume certification: **BLOCKED**.
- 10Y Dev/Validation data gate: **NOT READY** pending a fresh full-window audit of residual gaps after the 2019 overlay and evidence updates.
- 21-month Lockbox source-gap gate: **PASS** in the existing v18 audit; derived output read-back and a fresh readiness run are still pending.
- Strategy backtest: **NOT RUN**.

No raw data was edited, no historical re-download/extraction was started, no MTF output was rebuilt, no strategy backtest was run, no paid operation was initiated, and `main` was not changed.
