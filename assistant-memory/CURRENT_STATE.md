# Current Working State

**Last reviewed:** 2026-12-14  
**Repository:** `saeid751/xauusd-research-backtest`  
**Memory branch:** `assistant/persistent-memory-system`  
**Status:** Initial snapshot; must be reconciled against live sources before each task.

## Global priorities
1. Continue XAUUSD research and market reporting.
2. Complete the Iran equities data acquisition, symbol universe, persistence, and QA pipeline.
3. After Iran equities is operational, begin crypto data/source work.
4. Maintain two distinct daily-report parts: (I) same-day market and symbol opportunities; (II) progress/results/next steps of profitable-setup research for each market.

## XAUUSD
- Instrument is **XAUUSD / Gold vs US Dollar**, not XAUUSDT.
- User's broker context: LiteFinance MT5. Dukascopy is a separate historical OTC feed and must not be represented as the broker's identical feed.
- Historical pipeline decisions and audit details: see `research-hub/current-status.md`, `research-hub/lessons-learned.md`, `docs/DATA_POLICY.md`, and `research-hub/raw-m1-audit-runbook.md`.
- Repository Research Hub snapshot dated 2026-12-06 says data coverage is partial; raw M1 audit code is committed but execution against the actual archive was pending in that snapshot; formal profitability backtest is blocked pending data completion/audit. Re-check live workspace and repository before relying on this.
- User memory reports the corrected timeframe build exists in `data/corrected/xauusd_timeframes` with 3,976 files and hashes matching its corrected manifest; this is prior conversation context, not independently verified in this commit.
- User memory reports M1 archive counts as of 2026-12-06: Bid 435,666 and Ask 435,667, spanning 2003-05-05 to 2026-12-04; spread statistics belong to Dukascopy feed, not LiteFinance. Verify before updating.
- Do not repeat completed March–May 2026 audit without specific new evidence; one documented missing April minute was within the recorded tolerance.
- Strategy profitability: no validated profitable setup is established by this snapshot. Keep hypotheses separate from tested results.

## Iran equities
- **Current priority:** finish the Iran stock-market data pipeline before moving crypto to active extraction/research.
- Recent conversation records show work on identifying a viable source, universe/symbol handling, extraction, storage, and backtest readiness. However, this snapshot does not contain a verified final source, complete symbol inventory, row counts, date coverage, manifest, hashes, or independent read-back evidence.
- Therefore current status is **IN_PROGRESS / exact extraction state UNKNOWN** until live project files and the latest execution report are inspected.
- Excluded/delisted symbols should not be included by default unless needed for survivorship-bias control and historical universe reconstruction; clarify their purpose in the research design.
- Do not claim extraction is complete until coverage, symbol counts, duplicates, gaps, hashes, persistence, and independent read-back pass.

### Latest Iran equities extraction audit — 2026-12-14 (Deepnote live read)
- Project: `Iran Market Data Extraction QA` (`41581996-4632-45cc-9a41-3b63755ce5a4`); notebook `8df8bb50232848ac9011ce2a0b6a5e9b`.
- Source feasibility: TSETMC CDN daily market-wide endpoint `/api/ClosingPrice/GetInstrmentsHistoryInDay/YYYYMMDD` works. Earlier single-symbol endpoint `/api/ClosingPrice/GetClosingPriceDailyList/{InsCode}/0` returned 4,701 فولاد rows from 2007-03-11 to 2026-12-13. Five-symbol tests returned valid HTTP 200/JSON; فولاد client QA passed.
- Instrument master candidate inventory: 3,530 rows/unique IDs in the discovery stage; 1,358 candidates were classified as بورس/فرابورس/پایه. This is a preliminary candidate universe, not yet a historically validated active-symbol universe.
- Full market-wide daily archive run was launched for 2003-01-01 through 2026-12-13. The run planned 7,492 candidate sessions and reported 6 already checkpointed. Its latest saved output reached progress marker 1,175/7,492 (about 15.7%) before the run status became `stopped`; it was not complete. Current Deepnote project inventory: 1,199 raw daily JSON.GZ files (10,800,544 bytes), manifest 831,752 bytes, log `reports/tsetmc_full_extraction_v3.log` 865,965 bytes.
- The project status file explicitly says `INCOMPLETE`; `data/derived/tsetmc_instrument_master.jsonl` is only a two-session probe (2026-12-12 and 2026-12-13), not the historical universe. The extractor is designed to rebuild the master only after the entire date range finishes with zero failed dates.
- Deepnote run `e6f1f525-bf0a-4bb7-abd2-bb4a8e3cfc67` ended `stopped`, with error indicating execution was aborted (kernel interruption/restart). A scheduled continuation check is recorded for 19:30 Asia/Tehran; inspect that run and resume from the verified manifest checkpoint, never start a duplicate or overwrite raw files.
- Raw daily files and manifest currently reside in Deepnote project storage, not in the GitHub repository or a final canonical archive. No Parquet/DuckDB normalized symbol histories, independent complete archive QA, corporate-action adjusted series, or backtest results are verified yet.
- Conclusion: source and extraction method are proven; bulk extraction is underway but incomplete; no setup profitability conclusion is possible yet.

## Crypto
- Priority is after Iran equities pipeline is operational.
- Status: **NOT_STARTED / source feasibility not yet verified in this snapshot**.
- When starting, distinguish spot vs perpetual/futures, exchange, symbol history/inception, delistings, funding/OI availability, timezone, and fees. Do not assume a universal ticker maps to the same instrument across venues.

## Profitable-setup research
- XAUUSD: preserve the staged baseline-first approach (trend/momentum/breakout/mean reversion/volatility/session, then ICT FVG/OB/sweep/MSS). Use predefined splits and cost-aware OOS/robustness tests from the project record. Do not run or claim formal profitability results on unaudited/incomplete data.
- Iran equities: setup research must follow verified stock universe, corporate-action-aware adjusted data, delisting/survivorship handling, and tradability/fees/limits modeling.
- Crypto: setup research follows verified exchange-level history and fee/funding/slippage model.
- For all markets: log hypotheses, exact rules, parameter search space, sample size, expectancy, PF, drawdown, MAE/MFE, costs, OOS results, multiple-testing controls, and independent review.

## Daily reporting automation
- Existing automation title: `گزارش یکپارچه سه بازار`.
- A live inspection on 2026-12-14 reported it enabled, daily at 16:30 Asia/Tehran, next run 2026-12-15 16:30 +03:30.
- Run history showed 2026-12-14 scheduled execution recorded completed; started 17:56 UTC and completed 17:58 UTC (17:26 Tehran). Delivery status was `unknown`; the user reported not receiving the report.
- Do not describe this as a deleted or disabled schedule. Delivery/notification failure remains undiagnosed.
- Existing prompt covered market monitoring but omitted mandatory GitHub archival and per-market setup-research progress. On 2026-12-14 the existing automation prompt was updated in place to read this memory, archive each daily report and update CURRENT_STATE/DECISIONS on branch assistant/persistent-memory-system, and use the two-part report structure. Schedule was preserved: daily at 16:30 Asia/Tehran; no duplicate automation was created. The updated prompt was verified by re-reading the automation.

## Current memory system
- This directory is a dedicated assistant memory area.
- It was created on branch `assistant/persistent-memory-system`, based on `docs/assistant-global-work-protocol`.
- It is not merged to `main`; do not merge without explicit user approval.
- Daily notes must be appended in `daily/YYYY-MM-DD.md` and current-state pointers updated after each meaningful work session.


### Iran equities extraction — live recheck (2026-12-14, latest)
- Re-read the global protocol from `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` on the memory branch because the previously referenced `docs` branch ref no longer resolves (GitHub 404); the document content is available at `assistant/persistent-memory-system/docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` (blob SHA `5a3f1e2da19384ebd1c331f84437d0f1e37dd315`).
- Latest Deepnote run remains `STOPPED`: `e6f1f525-bf0a-4bb7-abd2-bb4a8e3cfc67`, started 2026-12-14 07:45:50 UTC and ended 14:11:10 UTC, aborted due to kernel interruption/restart. It is not currently running.
- Latest extraction log reaches progress marker 1,193 / 7,492 (15.92%); 6,299 candidate dates remain. Latest raw daily file was written 2026-12-14 14:11:00 UTC. Project inventory: 1,199 raw daily gzip files; manifest 831,752 bytes; v3 log 865,965 bytes.
- Measured elapsed run duration was about 6h25m for 1,193 processed candidates, approximately 19.4 sec/candidate on average. Linear estimate for the remaining 6,299 candidates is about 34 hours of actual processing/network time. This is an estimate from the observed run, not a completion guarantee.
- Active continuation automation: `Continue Iran Market Archive`, ID `6b1fa015bcd08191b9b1f2cca3447301`; enabled, daily at 19:30 Asia/Tehran, next check 2026-12-14 19:30. Its prompt says inspect the current run/manifest first and resume in chunks of up to 1,000 dates only if stopped; never duplicate an active run, overwrite raw data, upgrade to paid hardware, or transfer without approval. No runs are recorded for this continuation automation yet.
- Calendar estimate: roughly 7 daily chunks/checks at the configured 1,000-date maximum, assuming the observed throughput persists and each scheduled continuation succeeds. Recalculate from actual progress at every check.
- The project status file was stale (it still said the bulk run was running and showed 29 checkpoints); it was updated to reflect the stopped run and latest log progress. Archive remains INCOMPLETE; instrument master remains a 2-session probe only. No normalization, full QA, corporate-action adjustment, or backtest is complete.


### Mandatory post-save data verification rule — 2026-12-14
- User explicitly requires that extracted data be tested again after storage so defects are not discovered only later during backtesting.
- Updated the existing active continuation automation `Continue Iran Market Archive` (ID `6b1fa015bcd08191b9b1f2cca3447301`) without changing its daily 19:30 Asia/Tehran schedule.
- Its prompt now mandates independent read-back of EVERY saved gzip file from disk in a fresh process/kernel; compressed and decompressed SHA-256 comparison; gzip/JSON/schema/date/row-count/unique-ID/required-field/logical checks; strict NO_DATA validation; full candidate-calendar/manifest/orphan/conflict reconciliation; rebuilding and independent read-back of the historical instrument master; and negative-control corruption tests on temporary copies only.
- Archive can only be labeled VERIFIED_COMPLETE if all dates and all stored files pass, master read-back passes, and negative controls detect corruption. Any mismatch keeps status INCOMPLETE/FAIL and blocks backtesting. Raw files remain immutable; no unapproved overwrites/transfers/paid upgrades.
- Automation prompt was re-read through a fresh peek and verified to contain full-archive QA, fresh-process read-back and negative-control requirements. Schedule and enabled state remained unchanged.


### XAUUSD live access and validation recheck — 2026-12-14 (latest)
- Re-read `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` from this branch; blob SHA `5a3f1e2da19384ebd1c331f84437d0f1e37dd315`.
- User clarified the active scope: continue extraction correctness and full candle validation only. Do not start Kaggle transfer, new storage/publishing, backtests, or new heavy downloads before complete validation.
- Live Deepnote project `XAUUSD Research & Backtest` (`e76277dc-32f9-47d4-9b37-8b58ba50c077`) inventory currently contains 306 files and only two raw M1 CSVs, both March 2025 sample files (`data/sample_month/XAUUSD_2025-03_M1_BID.csv`, `...ASK.csv`). It does not contain the 566-file complete-month archive or the reported full derived Parquet archive. The project includes a manifest and code, but the manifest alone is not the candle data.
- Separate QA project `XAUUSD PR23 isolated QA 2026-12-13` (`9488a907-6355-4259-a061-964e9d708e5f`) contains audit scripts/reports and calendar evidence, not a verified live full raw archive mounted for a fresh audit. Existing v18 report remains `BLOCKED`; it is a historical audit, not a fresh run against the current Freebuff archive.
- Tool inventory exposes no Freebuff connector/action or filesystem. Do not send opaque/unreviewed code to Freebuff or claim execution there. Current environment cannot read the Freebuff archive directly.
- Existing v18 evidence remains: 702 expected-open missing M1 minutes over full archive (139 in Dev 2016–2022; 57 in Validation 2023–2024; 0 in Lockbox 2025–2026), plus three documented closure/archive conflicts; this keeps the research data gate BLOCKED. These are prior report values, not a new live scan.
- No extraction, download, upload, storage transfer, raw modification, or backtest was run in this recheck. Exact next dependency: expose the existing full raw BID/ASK archive to an executable connected environment (or provide a supported direct connector); then run the complete read-only candle-level audit on those exact files. Do not re-download already-existing data.
- Do not call the archive fully extracted or candle-correct until fresh source-level and independent read-back validation passes.


### XAUUSD sample candle QA execution — 2026-12-14
- Executed a read-only Deepnote audit on the only raw files actually present in the main project: March 2025 BID/ASK (not the full archive). Run `2cc7ee0b-540c-4d9c-9eae-0fe5af17ce16`, notebook block `054ab6eb5f3e4202807a16cb6ee05261`, completed successfully.
- Both files PASS file-size and SHA-256 against manifest, row counts 36,780 each, manifest first/last UTC timestamps, timestamp parse, monotonic order, uniqueness, OHLC geometry, finite/nonnegative volume, and zero-volume/non-flat check. BID/ASK unmatched timestamps 0; negative/zero close-spread rows 0; mean close spread 0.6776646275.
- An earlier existing sample-check block produced `FAIL_OR_REVIEW` only because it compared equivalent timestamps as differently formatted strings (`T` vs space). Corrected check parses both to UTC timestamps and confirms PASS. No source data was changed.
- Scope is strictly one sample month. This does not certify the remaining 282 months, the complete extraction, session-calendar completeness, derived timeframes, or full archive integrity.


### Freebuff handoff root-cause recheck — 2026-12-14
- Re-read global protocol and assistant-memory startup files before investigating.
- GitHub Issue #1 is explicitly an autonomy/capability investigation and contains prior findings: Freebuff does not poll GitHub issues/commits or start new turns from webhook/schedule; a user must manually start a turn. The repo's `.github/workflows/freebuff-inbox.yml` only imports Issue #1 comments into `reports/FREEBUFF_INBOX.md`; it does not invoke Freebuff or run extraction.
- Latest inbox monitor run `49215128865` (2026-12-14 04:50:52 UTC) failed before runner assignment (`runner_id=0`, `steps=[]`). Therefore even the comment-import workflow did not complete in that run; it is not an extraction workflow.
- Latest Freebuff-specific task comments on Issue #1 (2026-12-12) explicitly requested execution of PR #23 code/tests and a full read-only M1 audit against the existing Kaggle dataset; they do not establish that Freebuff executed it. The comments are user-authored handoffs, not execution logs/results.
- Deepnote isolated QA project `9488a907-6355-4259-a061-964e9d708e5f` contains audit scripts and old Kaggle-derived reports. Its latest run `3b6726aa-d49a-499f-bdbc-7e267e9114ec` only probed runtime binaries: Python 3.12.16 and Git present; Node/npm/npx/dukascopy-node absent. This is not a downloader run. Earlier v18 calendar report was produced by a Kaggle notebook kernel against dataset commit `7759a6fee6acd9d1eb2eb9ca18611ce466f2d5d9`, not by Freebuff, and returned `BLOCKED` (702 expected-open missing minutes, three closure conflicts).
- Deepnote main project `e76277dc-32f9-47d4-9b37-8b58ba50c077` still exposes only two raw M1 sample CSVs, not the complete 566-file archive. The local subset audit script `scripts/audit_freebuff_local_subset.py` expects only `qa/kaggle_subset_2011_2015/` and reports `PASS_LOCAL_SUBSET_ONLY`; it is not a full archive audit.
- Root cause established: task handoff was placed in GitHub Issue #1 assuming Freebuff would discover/execute it; that assumption is false for this Freebuff setup. The scheduled GitHub workflow is only an inbox importer, not an agent trigger. No evidence of full Freebuff extraction or candle audit execution exists in the inspected logs. Do not say Freebuff completed it.
- Current requirement remains: use the actual existing archive in the Freebuff workspace; do not re-download or transfer; execute extraction gap audit and candle-level validation there only after Freebuff is manually started in its existing workspace. Need direct execution evidence (commands, output, report, commit/issue response). No such evidence is currently available to ChatGPT through connected tools.


### User-provided 2026-12-14 15-residual-gaps completion update — independent GitHub verification
- Issue #1 comment 7706250304 exists at 2026-12-14T16:33:48Z, authored by GitHub user saeid751. It is a posted report, not itself proof of execution.
- The report's claimed commit 1c1f89f60eefd3ad4e4bd9548a495b9253df6420 does not resolve in this repository (GitHub API 422: no commit found). The stated branch research/combined-10y-21m-backtest-2026-12-10 actually points to 571f44c9073f3b7c4896cf0b7929a296e27a45cd, whose tree does not contain reports/xauusd_m1_audit.json, reports/full_audit/xauusd_gap_classification.json, or scripts/classify_xauusd_gaps.py.
- PR #23 remains open/draft, head branch fix/xauusd-candle-gap-root-cause-2026-12-12, head SHA 21f7e5e8517bf2853e8936f58b74ee0b33142bc9, base research/xauusd-backtest-ready-audit-2026-12-11; not merged. The comment's claimed 1c1f commit is not the PR head or combined research branch head.
- Actual committed v18 report on PR #23 branch is reports/data_quality/xauusd_calendar_gap_reclassification_v18_2026-12-13.json, blob SHA b030150f04579e4431fdc48bd82dc2267bdf38df. It explicitly says it is an overlap reclassification of the existing v16 inventory, NOT a fresh raw timestamp scan. It reports 702 expected-open minutes full archive, 139 Dev, 57 Validation, Lockbox 0; this is not the claimed new 15-gap audit.
- The report says 15 gaps total minutes about 7,230, but summing its own listed durations yields 8,248 minutes (per side; both BID and ASK share the list). This discrepancy needs correction.
- It claims all 10 structural checks but enumerates 11 checks (1-11). Its text says 499 UNCLASSIFIED → 1016 + 233 + 370 + 15; this sum is 1,634, which needs scope/denominator clarification against the 1,632 gap runs per side and earlier 499 unclassified subset.
- Latest Freebuff inbox monitor run triggered by that comment is #49336365957, failed in job 151819193099 with runner_id=0, empty steps=[]; no workflow test/extraction was executed by that action.
- Current evidence therefore supports: comment registered, PR still unapproved, but claimed new full audit/report/commit are not independently verifiable in GitHub. Do not mark full archive correctness PASS or approve transfer. No data or branches modified during this verification.


## Daily verified update — 2026-12-15 (16:47 Asia/Tehran)
- Daily report archived at `assistant-memory/daily/2026-12-15.md` on `assistant/persistent-memory-system`; market snapshot time and source links are included there.
- Gold: Reuters reported spot $3,696.49 at 12:01 UTC; FXMARE indicative XAU/USD $3,709.95 at 13:13 UTC (+1.24%), day range $3,656.72–$3,711.79. PPI November release scheduled 17:00 Tehran. Daily technical summary from FXMARE is Sell (3 sell/2 buy), but multi-timeframe candles are unavailable; NO TRADE.
- Iran market: TSETMC-derived close 24 Azar, TEDPIX 10,191,840 (+0.94%), equal-weight 3,176,008 (+1.33%). Fund quotes/NAV and 18k gold/coin are recorded in daily report; عیار quote is stale from 23 Azar, clearly labeled. No personal portfolio P/L inferred.
- Crypto: 12:10 UTC snapshot BTC $45,480 (-2.80%), ETH $1,391 (-3.98%), total cap $1.67T, BTC dominance 54.7%, Fear & Greed 5. No verified multi-timeframe setup; NO TRADE.
- Iran extraction live recheck: project `41581996-4632-45cc-9a41-3b63755ce5a4`, notebook `8df8bb50232848ac9011ce2a0b6a5e9b`. Manifest read-back through line 2610 reaches 2011-05-12. Latest dry-run report says 2,610 terminal dates of 7,498 and 4,888 pending (34.8% terminal). Latest run `a7235944-76d5-48a9-ae31-7a8ab274f4cd` ended `internal_error` at 2026-12-15 09:05 UTC: executor terminated before completion. No active bulk run; full file read-back/hash audit remains incomplete, prior attempts hit KeyboardInterrupt/rate limit. Archive remains INCOMPLETE; no normalization/master QA/backtest or GitHub/Kaggle transfer verified.
- XAUUSD research remains BLOCKED pending access to the full raw archive and fresh source-level audit. March 2025 sample QA passed only for that sample month; not a full-archive certification. No profitability metrics or validated ICT setup.
- Crypto pipeline remains NOT_STARTED, queued behind operational verification of Iran equities pipeline.
- No raw data changed/deleted; no heavy download, transfer, paid upgrade, or backtest performed. No merge to main.
- Next executable work: resume Iran extraction in one controlled chunk after rate limit clears; independently validate all saved raw files and manifest; build/read-back historical instrument master; only then normalize and research setups.
