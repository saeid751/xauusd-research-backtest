# Current Working State

**Last reviewed:** 2026-12-16 17:11 Asia/Tehran (13:41 UTC)  
**Repository:** `saeid751/xauusd-research-backtest`  
**Memory branch:** `assistant/persistent-memory-system`  
**Main branch:** no changes made; no merge performed.

## Global priorities
1. XAUUSD market monitoring and data correctness/research.
2. Finish Iran equities acquisition, historical universe, persistence and full QA pipeline.
3. Start crypto data/source pipeline only after Iran equities pipeline is operational and verified.
4. Daily reports remain two-part: same-day market opportunities; empirical setup-research progress/results for all three markets.

## Latest daily report
- `assistant-memory/daily/2026-12-16.md`
- Commit: `2a40e9e9b07ec84231ac28e99b9904249a3d3941`
- Includes timestamped sources, explicit data limitations, NO TRADE decisions, project status and this run's access error.

## XAUUSD
- Instrument: XAUUSD / Gold vs US Dollar, not XAUUSDT. User broker is LiteFinance MT5; Dukascopy is a distinct OTC historical feed.
- Keep M1 BID/ASK separate, UTC canonical; derived timeframes require documented aggregation and QA.
- Latest market snapshot 2026-12-16: Reuters spot $3,660.95 at 12:37 UTC, down 1.2% on the day. DXY reported 106.326 at 11:41 UTC; US 10Y around 4.84%. Strong dollar/inflation and rate-hike expectations are near-term headwinds.
- Multi-timeframe OHLC candles were not available in this report run. W1/D1/H4/H1/M15/M5 indicators, PDH/PDL/PWH/PWL, session highs/lows, sweep/BOS/CHoCH/FVG/OB were not verified; no real annotated chart was available. NO TRADE.
- Data gate: **BLOCKED** for formal backtest. The latest connected Deepnote inventory previously exposed only March 2025 BID/ASK sample files. Sample QA passed (36,780 rows each, timestamp match, OHLC/volume checks), but does not certify full archive.
- Historical v18 calendar report recorded 702 expected-open missing M1 minutes and three closure/archive conflicts; it was not a fresh raw scan. Do not treat it as current full archive audit.
- No new backtest, profitability metric, or OOS result on 2026-12-16. Baseline-first then ICT hypothesis remains unvalidated.
- No new data extraction, transfer, publication, or raw-data modification performed.

## Iran equities — current project priority
- Source feasibility previously verified: TSETMC market-wide daily endpoint `/api/ClosingPrice/GetInstrmentsHistoryInDay/YYYYMMDD`; single-instrument endpoint previously returned 4,701 فولاد rows from 2007-03-11 through 2026-12-13.
- Historical candidate instrument inventory: 3,530 unique IDs discovered; 1,358 preliminary بورس/فرابورس/پایه candidates. Not yet a validated historical universe.
- Last verified extraction snapshot (2026-12-15): target calendar 7,498 candidate dates; 2,610 terminal PASS/NO_DATA (34.8%); 4,888 pending. Last run `a7235944-76d5-48a9-ae31-7a8ab274f4cd` ended `internal_error` at 2026-12-15 09:05 UTC: executor terminated before completion.
- 2026-12-16 live Deepnote API read attempt failed with `FORBIDDEN: workspace plan doesn't include API v2`. Therefore today's run status/progress is **UNKNOWN**, not presumed stopped or failed. No paid upgrade requested or made.
- Raw gzip/JSON archive and manifest remain in Deepnote project storage according to last verified inventory; not confirmed transferred to GitHub/Kaggle. No historical instrument master beyond a two-session probe, normalized per-symbol archive, corporate-action-adjusted series, or full independent file QA is verified.
- Status: **INCOMPLETE / NOT BACKTEST READY**. Do not backtest until date/calendar reconciliation, every-file hash/schema/date/row/id validation in a fresh process, negative controls, instrument master rebuild/read-back, survivorship and corporate-action treatment all pass.
- Next: regain supported read access to existing Deepnote project, inspect active runs/manifest first, resume one bounded chunk only if no run is active; never duplicate, overwrite raw data, transfer or upgrade paid without approval.

## Crypto
- Pipeline status: **NOT_STARTED**. Begin only after Iran equities pipeline is operational and verified.
- Future data design must identify exchange, spot/perpetual instrument, quote currency, listings/delistings, fees, funding, slippage and timezone. Never mix venue prices or use spot candles as perpetual fills.
- No setup backtest or profitability result exists.

## User portfolio context
- Fund allocations (nominal): Atlas 5m, Tavan 3m, Ayar 2m, Daruno 3m, Avand 1m IRR-toman; total 14m toman.
- Do not calculate portfolio market value or personal P/L without unit counts and acquisition prices. Daily prices/NAV/flows are market snapshots only.

## Research methodology and decision gates
- Run simple baselines before complex ICT/price-action variants.
- Predeclare rules, parameter ranges, development/validation/lockbox splits, cost assumptions and multiple-testing controls.
- Log N, expectancy, PF, drawdown, MAE/MFE, costs, OOS/robustness and independent review.
- Preserve negative/inconclusive results. Never claim a profitable setup without reproducible cost-aware out-of-sample evidence.
- Keep raw data immutable; no expensive downloads, paid upgrades, destructive changes, or main-branch merges without explicit approval.

## Persistent memory and automation
- Read global protocol, START_HERE, CURRENT_STATE, DECISIONS and latest daily note at task start.
- Current daily report automation is intended to remain active. This run did not create a duplicate automation or change the schedule.
- Historical details and prior audits remain in prior daily notes, project reports and DECISIONS.md; this file is the current pointer/snapshot.
