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
