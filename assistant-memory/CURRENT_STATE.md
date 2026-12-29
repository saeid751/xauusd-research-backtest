# Current Working State

**Last reviewed:** 2026-12-17 17:21 Asia/Tehran (13:51 UTC)  
**Repository:** saeid751/xauusd-research-backtest  
**Memory branch:** assistant/persistent-memory-system  
**Main branch:** no changes made; no merge performed.

## Global priorities
1. XAUUSD market monitoring and data correctness/research.
2. Finish Iran equities acquisition, historical universe, persistence and full QA pipeline.
3. Start crypto data/source pipeline only after Iran equities pipeline is operational and verified.
4. Daily report structure: (I) same-day markets/opportunities; (II) empirical profitable-setup project status for all three markets.

## Latest daily report
- assistant-memory/daily/2026-12-17.md
- Commit: f96dbaaf3f01a1c2b89c903460fc50dc2cd4f31b
- Timestamped market snapshots, explicit NO TRADE decisions, project progress and Deepnote API access blocker recorded.

## XAUUSD
- Instrument XAUUSD / Gold vs US Dollar, not XAUUSDT. User broker LiteFinance MT5; Dukascopy is a distinct OTC historical feed.
- 2026-12-17 Reuters spot snapshot: $3,679.65 at 10:43 UTC; +0.6% at that time after prior-session two-week low. Reuters attributes support to softer dollar/value buyers; higher 10Y yield and 83% Jan Fed hike pricing capped upside.
- DXY observation 106.272 at 09:50 UTC (Yahoo Finance via Kaporal Intelligence); Investing daily derived snapshot ~106.33. US 10Y 4.937% daily snapshot; exact quote timestamp unavailable.
- Multi-timeframe OHLC candles were not available. W1/D1/H4/H1/M15/M5 indicators, PDH/PDL/PWH/PWL, session highs/lows, sweep/BOS/CHoCH/FVG/OB remain unverified. No annotated live chart. NO TRADE.
- Data gate remains BLOCKED for formal backtest. Last known connected Deepnote project only exposed March 2025 BID/ASK sample files. Sample QA passed (36,780 rows each, timestamp match, OHLC/volume checks), not a full archive certification.
- Historical v18 calendar report recorded 702 expected-open missing M1 minutes and three closure/archive conflicts; not a fresh raw scan.
- No new backtest or profitability/OOS metrics on 2026-12-17. Baseline-first then ICT hypothesis remains unvalidated.
- No extraction, transfer, publication, or raw-data modification performed.

## Iran equities — current project priority
- Source feasibility previously verified: TSETMC market-wide daily endpoint /api/ClosingPrice/GetInstrmentsHistoryInDay/YYYYMMDD; single-instrument endpoint returned 4,701 فولاد rows from 2007-03-11 through 2026-12-13.
- Preliminary candidate instrument inventory: 3,530 unique IDs; 1,358 preliminary بورس/فرابورس/پایه candidates; not a validated historical universe.
- Last verified extraction snapshot (2026-12-15): target calendar 7,498 candidate dates; 2,610 terminal PASS/NO_DATA (34.8%); 4,888 pending. Last run a7235944-76d5-48a9-ae31-7a8ab274f4cd ended internal_error at 2026-12-15 09:05 UTC: executor terminated before completion.
- 2026-12-17 live Deepnote get_project and list_notebook_runs both failed with FORBIDDEN: workspace plan doesn't include API v2. Current run/Manifest state is UNKNOWN, not presumed stopped or failed. No paid upgrade requested or made.
- Raw gzip/JSON archive and manifest remain in Deepnote project storage according to last verified inventory; not confirmed transferred to GitHub/Kaggle. Full file read-back/hash audit, historical instrument master, normalized per-symbol archive and corporate-action adjusted series are not verified.
- Status INCOMPLETE / NOT BACKTEST READY. Do not backtest until date/calendar reconciliation, every-file hash/schema/date/row/id validation in a fresh process, negative controls, instrument master rebuild/read-back, survivorship and corporate-action treatment pass.
- Next: regain supported read access to existing project, inspect active runs/manifest first, resume one bounded chunk only if no run is active. Never duplicate, overwrite raw data, transfer or upgrade paid without approval.

## Crypto
- Pipeline NOT_STARTED. Begin only after Iran equities pipeline is operational and verified.
- Future data design must identify exchange, spot/perpetual instrument, quote currency, listings/delistings, fees, funding, slippage and timezone. Never mix venue prices or use spot candles as perpetual fills.
- 2026-12-17 snapshot from CoinDesk CC/CoinGecko at 13:28 UTC: BTC $45,512 (+3.76% 24h, -5.52% 7d); ETH $1,438 (+4.87% 24h, -2.23% 7d). Market cap $1.71T at 12:57 UTC; BTC dominance 53.4%; Fear & Greed 8 at 00:00 UTC. No verified multi-timeframe setups; NO TRADE.
- No setup backtest or profitability result exists.

## Iran market and user portfolio
- Tehran market closed on 2026-12-17 (Thursday); latest session 2026-12-16 / 25 Azar: TEDPIX 10,378,505 (+1.83%), equal-weight 3,239,561 (+2.00%), retail stock/right trading value 69.93T toman. No stock selection due incomplete breadth/sector flow evidence.
- 2026-12-17 AlanChand snapshot 13:10 Tehran: 18k gold 25,197,380 toman/g; Emami coin 254,000,000 toman; reported coin bubble +1.90%, 18k gold −1.23%.
- User nominal allocations: Atlas 5m, Tavan 3m, Ayar 2m, Daruno 3m, Avand 1m toman; total 14m. Do not calculate portfolio value or personal P/L without units and acquisition prices. Latest fund price/NAV snapshots are prior session (25 Azar), not today's executable quotes.

## Research methodology and decision gates
- Run simple baselines before complex ICT/price-action variants.
- Predeclare rules, parameter ranges, development/validation/lockbox splits, cost assumptions and multiple-testing controls.
- Log N, expectancy, PF, drawdown, MAE/MFE, costs, OOS/robustness and independent review.
- Preserve negative/inconclusive results. Never claim a profitable setup without reproducible cost-aware out-of-sample evidence.
- Keep raw data immutable; no expensive downloads, paid upgrades, destructive changes, or main-branch merges without explicit approval.

## Persistent memory and automation
- Read global protocol, START_HERE, README, CURRENT_STATE, DECISIONS and latest daily note at task start.
- Current daily report automation is intended to remain active. This run did not create a duplicate automation or change the schedule.
- Historical details and prior audits remain in prior daily notes, project reports and DECISIONS.md; this file is the current pointer/snapshot.


## Daily update — 2026-12-18 16:43 Asia/Tehran
- Daily report: `assistant-memory/daily/2026-12-18.md` (written to `assistant/persistent-memory-system`; independent read-back completed successfully; file SHA `f5b971e360d95ac055c3c231246d4ff87c1cbcbd`).
- XAUUSD: Reuters spot snapshot $3,654.38 at 09:31 UTC, down 1.1%; second consecutive weekly decline risk. DXY 106.11 at 11:42 UTC; 10Y 4.972% in WSJ Friday report, exact quote time unavailable. No synchronized OHLC for W1/D1/H4/H1/M15/M5; all derived levels/indicators and ICT structure unverified; NO TRADE.
- Iran: Friday closed. Sources conflict on latest trading date: BourseEye says 25 Azar; Tindex shows a 26 Azar snapshot (87.53% positive, net retail inflow 5,265bn toman). Treat 26 Azar figures as secondary pending TSETMC reconciliation. Gold 18k 24,968,840 toman/g and Emami 253.5m toman at AlanChand 15:05 Tehran; reported bubbles -1.63% and +2.21%. Fund prices mostly 25 Azar; NAV timestamps are not synchronized across all five funds. No personal P/L calculation without units/cost basis. No stock recommendation.
- Crypto: CUNEX/CoinMarketCap snapshot 11:10 UTC BTC $44,663.76 (-2.14% 24h), ETH $1,445.19 (+0.83%), total market cap $1.66T, 24h volume $68.51B, BTC dominance 54.1%. Subsequent reports show BTC below $44,500; snapshots differ by venue/time. OHLC and derivatives data not adequate for 20-asset technical screening; NO TRADE.
- Research: Iran equities remains priority, INCOMPLETE / NOT BACKTEST READY. Deepnote get_project and list_notebook_runs both returned FORBIDDEN: workspace plan doesn't include API v2. Current run/Manifest UNKNOWN; no duplicate run, paid upgrade, or data write. Last saved pipeline snapshot remains 2,610/7,498 terminal (34.8%), 4,888 pending; last known run a7235944-76d5-48a9-ae31-7a8ab274f4cd internal_error on Dec 15, not independently refreshed today.
- XAUUSD archive/backtest still blocked; only prior March 2025 sample QA is known (36,780 rows each BID/ASK), not full archive validation. No new backtest metrics. Crypto pipeline NOT_STARTED until Iran pipeline is operational.
- No changes to raw data, no downloads, no paid actions, no main writes or merges. Sunday historical study remains due on Sunday only.


## Daily update — 2026-12-19 17:15 Asia/Tehran
- Daily report: `assistant-memory/daily/2026-12-19.md`; covers dated snapshots for XAUUSD, Iran equities/gold/funds and crypto, plus research status. Read-back verification performed after write (see commit record).
- XAUUSD: last available market snapshot is Friday 18 Dec, not a live Saturday quote. Reuters spot $3,657.16 at 19:03 UTC; DXY 106.29 close at 21:59:58 UTC (Yahoo Finance); US 10Y around 4.978–4.979% in Friday reports. BEA PCE/Personal Income & Outlays Nov release scheduled Dec 23 08:30 EST = 17:00 Tehran. No synchronized OHLC for six requested timeframes; indicators/ICT levels unverified; NO TRADE.
- Iran market: Saturday 28 Azar session active. Secondary market reports: TEDPIX 10.611m (+2.25%), equal-weight 3.309m (+2.17%), about 8.6T toman retail inflow and 87% positive symbols; reports differ on total traded value (53.322T vs >73T), so not reconciled. No stock recommendation.
- 18k gold: Bonbast 12:31 Tehran 25,370,515 toman/g; Emami 255m toman; source snapshots earlier in day differ. Fund snapshots: Atlas 24,910.7 toman last / 24,869 close (12:42); Tavan 14,288.5 last / 14,296 close (12:58); Ayar 67,276 vs NAV 67,896 (Arznab 13:26; another source reports different NAV); Daruno 6,031.9 last and NAV 5,836.7 toman, +3.34% premium, +24.1bn toman retail flow (12:48); Avand 3,289.3 last vs NAV 3,290, -0.02% premium and -636.4bn retail flow (14:01). User allocations total 14m toman; no personal P/L without units and cost basis.
- Crypto: CoinGecko Dec 19 page snapshot BTC $46,942.05 (+5.6% 24h), ETH $1,574.87 (+10.3%); 24h ranges BTC 43,848.93–47,178.59 and ETH 1,420.40–1,586.39. Aggregated market cap snapshots vary by timestamp/provider. No venue-consistent OHLC/derivatives dataset for 20-asset technical screening; NO TRADE.
- Research: XAUUSD remains BLOCKED; no new backtest or OOS statistics. Iran pipeline remains INCOMPLETE / NOT BACKTEST READY; last known progress 2,610/7,498 (34.8%) is historical snapshot only, and current run/manifest status is UNKNOWN because no live Deepnote run/manifest read was available in this run. Crypto pipeline NOT_STARTED pending Iran pipeline.
- No raw data changed, no large downloads, payments, paid upgrade, or main-branch changes. Sunday historical study is due 20 Dec; do not report metrics unless actual reproducible backtest is run.

- تکمیل بررسی زنده Deepnote در 2026-12-19: دو فراخوانی مستقیم get_project و list_notebook_runs با پیام دقیق `FORBIDDEN: Your workspace plan doesn't include API v2` رد شدند؛ run/manifest همچنان UNKNOWN، بدون اجرای تکراری یا ارتقای پولی.


## Daily update — 2026-12-20 17:09 Asia/Tehran
- Daily report: assistant-memory/daily/2026-12-20.md; committed to assistant/persistent-memory-system.
- XAUUSD: Reuters last Spot snapshot remains Friday 18 Dec $3,657.16 at 19:03 UTC; DXY 106.29 close 18 Dec; US 10Y 4.978% in WSJ Friday report. Sunday gold perpetual snapshot $3,655.55 at 05:11 UTC is a separate thinly traded instrument, not Spot/LiteFinance. Spot scheduled to reopen 23:00 UTC (02:30 Tehran Monday) per Swiftedge; recheck then. No six-timeframe OHLC or annotated chart; NO TRADE.
- Iran: 29 Azar index snapshot at 09:49:26 Tehran showed TEDPIX 10,568,602 (-0.41%), turnover 43.22T toman. BourseEye 08:49 showed stale/contradictory zero-trade figures; Tindex 29 Azar retail-flow aggregate not independently reconciled. Final close/flow unknown; no stock pick. 18k gold 25,098,110 and Emami 252.5m toman at AlanChand 08:15; alternate sources later morning differed. Fund prices/NAV/flows all last verified 28 Azar, not today's quotes; no personal P/L without units and cost basis.
- Crypto: CoinGecko-derived snapshot 20 Dec 07:21 UTC BTC $46,621.53 (-1.16% 24h), ETH $1,551.72 (-1.18%), total market cap $1.72T, volume $38.81B, BTC dominance 54.1%, Fear & Greed 13. Binance spot aggregator 06:14 UTC gave BTC $46,660.56 and ETH $1,552.18. These are stale vs report time; no unified venue OHLC/derivatives for 20-asset scan; NO TRADE.
- Sunday historical study: hypotheses and pre-registration design documented (session sweep→displacement→FVG/OB retest; compare to baseline; Romano–Wolf, DSR/PBO/WFE/LCB, lockbox). No actual backtest was run because full raw archive/validated OHLC was not accessible. No N, expectancy, PF, drawdown, MAE/MFE, cost or OOS statistics are claimed.
- Iran equities pipeline remains INCOMPLETE / NOT BACKTEST READY. Fresh get_project and list_notebook_runs calls again returned FORBIDDEN: workspace plan doesn't include API v2; run/manifest UNKNOWN. Last stored snapshot remains historical only: 2,610/7,498 terminal (34.8%), 4,888 pending; run a7235944-76d5-48a9-ae31-7a8ab274f4cd had internal_error on 15 Dec.
- Crypto pipeline NOT_STARTED pending Iran pipeline verification. No raw-data mutation, large download, paid upgrade, or main-branch change. No new durable research decision was made; DECISIONS.md unchanged.


## Daily update — 2026-12-21 17:06 Asia/Tehran (13:36 UTC)
- Daily report: assistant-memory/daily/2026-12-21.md; created on assistant/persistent-memory-system. Commit: c3c36dff63b47a8e0461430da4c692326d331f77. Independent read-back succeeded; blob SHA e5571b1892eaff02986cb533d981e1194143473a; content length 11,780 characters.
- XAUUSD: Reuters Spot $3,635.23 at 12:56 UTC (16:26 Tehran), down 0.6% that day; February futures $3,652.40. DXY 106.39 Investing snapshot at 08:15:49 (timezone not specified); US 10Y ~4.996% early Monday (exact quote time unavailable); January 25bp hike probability 83% in Reuters. PCE + GDP third estimate scheduled Dec 23 08:30 EST = 17:00 Tehran. TraderWAI separate feed snapshot 11:15 UTC showed PDH 3,712.42, PDL 3,627.91, Asia H/L 3,689.85/3,643.84, London range to snapshot 3,640.41–3,656.37 and D1 ATR14 104.11; not verified against LiteFinance. No synchronized six-timeframe OHLC or annotated broker chart; indicators/ICT structure mostly unverified; NO TRADE.
- Iran equities: BourseEye/TSETMC-derived snapshot at 12:34 Tehran: TEDPIX 10,419,873 (-0.45%), equal-weight 3,290,922 (+0.34%), Farabourse 98,236 (+1.01%), stock turnover 58.8T toman, 456 up/300 down, net retail inflow +2.8T. Sector data: basic metals +0.52%, chemical products -0.59%, autos +0.95%, banks -1.27%, petroleum products -1.81%. No single stock selected.
- Iran gold: Tasnim 14:08 Tehran: 18k 24,971,000 toman/g, Emami 252.7m toman; ALTIN 12:00: 18k 24,846,900 and Emami 249.32m; Tahlil724 08:32 free USD 290,800. These are timestamp-specific, not same-time prices.
- Funds: Ravindex 30 Azar snapshots — Atlas last/close/NAV 25,059.1/24,468.9/24,300.1 toman; Tavan 13,994.9/13,659.1/13,720.1; Ayar 65,451.5/65,332.9/65,530.6; Daruno 6,253.9/6,150.9/5,948.4; Avand 3,297.2/3,296.5/3,299.6. Source timestamps differ (13:19–16:55 Tehran). Premium calculations use close where noted; Tavan last vs close/NAV must not be conflated. Allocations remain 14m toman total; no user P/L without units and cost basis.
- Crypto: CoinDesk CC/CoinGecko recorded snapshot 13:22 UTC: BTC $44,984 (-4.48% 24h), ETH $1,482 (-5.34%); total market cap $1.68T (-7.11%), 24h volume $50.3B, BTC dominance 53.9%, Fear & Greed 14/100. 20-asset market-cap screen recorded in daily report; no single-venue OHLC or synchronized derivatives metrics for all 20; NO TRADE.
- Iran pipeline live status check: Deepnote list_projects(nameContains="بورس") returned FORBIDDEN: Your workspace plan doesn't include API v2. Current Run/Manifest remain UNKNOWN; stored snapshot 2,610/7,498 (34.8%) is historical only. No duplicate run, paid upgrade, or data mutation.
- XAUUSD research remains BLOCKED for full archive certification/backtest; old March 2025 sample QA is not full archive validation. No new backtest metrics. Crypto pipeline NOT_STARTED pending Iran pipeline.
- No Sunday-only historical experiment was due (Monday). No raw data writes, large downloads, payments, paid upgrade, main-branch changes, or merges. DECISIONS.md unchanged; no durable methodology decision added.


## Daily update — 2026-12-22 (17:19 Asia/Tehran)
- Daily report: assistant-memory/daily/2026-12-22.md.
- Branch: assistant/persistent-memory-system; no main-branch write or merge.
- Market snapshot: Reuters reported XAU spot at $3,583.49 on Dec 22 (exact quote time not specified in snippet); FXStreet at 11:12 UTC reported around $3,590 and DXY 106.18. No current same-feed OHLC chart/indicator set was available; XAUUSD decision NO TRADE.
- Iran market: TSETMC-derived Fundai Dec 22 snapshot TEDPIX 10,419,889 and equal-weight 3,290,925. No complete current breadth/flow evidence; stock selection NO TRADE. Fund price/NAV timestamps differ; personal portfolio value/P&L not computed.
- Crypto: delayed Yahoo snapshot at 11:00 UTC BTC $45,560.99 / ETH $1,477.22; cross-source BTC quote differed. No venue-specific OHLC/derivatives confirmation; 20-asset screen only, no executable candidates; NO TRADE.
- Iran equities pipeline remains INCOMPLETE / NOT BACKTEST READY. Deepnote list_projects live check returned FORBIDDEN because workspace plan does not include API v2. Active run/checkpoint/manifest state therefore UNKNOWN; no duplicate run or paid upgrade was attempted.
- XAUUSD recovery V5 numbers (141 NOT_READY, 0 parity) remain user-reported and not independently reproduced in this run.
- No new backtests or verified profitability/OOS metrics for any market.
- Next: restore supported read-only Deepnote access and inspect existing run/checkpoint before resuming; then finish Iran pipeline QA before starting crypto pipeline. For XAUUSD, independently reconcile existing recovery outputs without repeating downloads or altering raw data.


## Daily update — 2026-12-23 16:38 Asia/Tehran (13:08 UTC)
- Daily report: assistant-memory/daily/2026-12-23.md; GitHub create-file commit 876e8e17c04b7a222ee4b753a46aede52a5d2a41.
- XAUUSD: Reuters Spot $3,602.53 at 12:29 UTC; DXY Reuters ~106.3 (+0.2%), Investing daily snapshot 106.32 with quote timezone unspecified; US 10Y Trading Economics daily 5.02% (exact quote time unspecified). BEA PCE Nov + Q3 GDP third estimate scheduled 13:30 UTC = 17:00 Tehran, still 22 minutes ahead at report time. No synchronized LiteFinance six-timeframe OHLC; indicators/ICT levels unverified; NO TRADE.
- Iran: latest TSETMC-derived market day visible in Fundai was Dec 22: TEDPIX 10,419,889, equal-weight 3,290,925. No Dec 23 index/breadth/flow snapshot independently confirmed. AlanChand 16:15 Tehran: 18k gold 24,911,120 toman/g, Emami 252m; reported bubbles 18k -0.09%, Emami +3.43%. Fundai fund pages mostly last trade Dec 21, Daruno Dec 16; NAV available for Atlas/Tavan/Ayar only (same date Dec 21). Avand/Daruno NAV not verified. No personal P/L without units and cost basis; no stock pick.
- Crypto: CoinDesk CC/CoinGecko recorded snapshot 13:04 UTC: BTC $47,220 (+4.59%), ETH $1,522 (+4.02%), total market cap $1.76T, 24h volume $76.8B, BTC dominance 53.9%, Fear & Greed 10 at 00:00 UTC. Twenty non-stable/non-wrapped assets screened by market-cap rank with volume figures; no venue-consistent OHLC/derivatives confirmation; NO TRADE.
- Iran equities pipeline remains INCOMPLETE / NOT BACKTEST READY. Fresh Deepnote list_projects call failed with FORBIDDEN: workspace plan doesn't include API v2; live project/run/manifest/checkpoint remains UNKNOWN. Historical snapshot 2,610/7,498 (34.8%) is not a live status. No duplicate run, paid upgrade, or data mutation.
- XAUUSD V5 report (141 NOT_READY, 0 exact BID/ASK parity) remains user-reported and not independently reproduced from raw archive. No new backtests or verified profitability/OOS metrics for any market. Crypto pipeline NOT_STARTED pending Iran pipeline verification.
- No Sunday-only historical study due (Wednesday). No raw-data writes, large downloads, payments, paid upgrade, main-branch changes, or merges. DECISIONS.md unchanged.
- Next: restore supported read-only Deepnote access and inspect existing run/checkpoint before resuming the Iran pipeline; independently inspect existing XAUUSD recovery artifacts without redownloading.

## Daily update — 2026-12-24 17:18 Asia/Tehran (13:48 UTC)
- Daily report: assistant-memory/daily/2026-12-24.md; report committed to 2755e77121ff2f5125f8032c54672368d31ec579 on assistant/persistent-memory-system.
- XAUUSD: Reuters spot $3,652.03 at 10:10 UTC; DXY 106.238 at 12:05 UTC; US 10Y ~5.013% at 08:47 GMT. November PCE headline 3.8% y/y and core 3.4%; CME FedWatch January hike odds 85%, March additional hike ~63%. No synchronized LiteFinance W1/D1/H4/H1/M15/M5 OHLC or annotated chart; derived indicators and ICT levels unverified; NO TRADE.
- Iran market: Thursday 3 Dey is non-trading day. Last visible TEDPIX 10,419,889 and equal-weight 3,290,925, Tindex timestamp 2 Dey 21:00 Tehran; source warns value was manually recorded and requires live data connection. No current breadth/sector flow; stock selection NO TRADE. 18k gold reported 24,904,200 toman/g and Emami 251.7m in a 07:56 Tehran article; separate archived closing snapshot differs (25,036,900 / 253.28m). Fundai last trading day Dec 21: Atlas 24,468.9 / NAV 24,300.7 toman; Tavan 13,659.1 / NAV 13,720.1; Ayar 65,305 / NAV 64,920.9; Daruno 6,150.9 and Avand 3,296.6 with NAV not confirmed in this run. User allocations 14m toman total; no personal P/L without units and cost basis.
- Crypto: CoinGecko snapshot via BTC Manang at 13:46:16 UTC BTC $48,643 (+3.91%), ETH $1,570.34 (+4.39%), market cap $1.804T, 24h volume $62.96B, BTC dominance 54.20%. Market-cap top-20 screen at 06:08 UTC produced 19 usable quotes after removing WBTC and excluding unquoted TON; not a current same-venue liquidity screen. No synchronized multi-timeframe OHLC or verified funding/OI/liquidations; NO TRADE.
- Iran equities pipeline remains INCOMPLETE / NOT BACKTEST READY. Fresh Deepnote list_projects(nameContains="Iran Market Data Extraction QA") returned FORBIDDEN: workspace plan doesn't include API v2. Run/Manifest/Checkpoint UNKNOWN. No duplicate run, paid upgrade, or data mutation.
- XAUUSD historical V5 report (141 NOT_READY, 0 exact BID/ASK parity) remains reported but not independently reproduced from raw archive. No new backtests or verified profitability/OOS metrics for any market. Crypto pipeline NOT_STARTED pending Iran pipeline verification.
- No raw-data writes, large downloads, payments, paid upgrade, main-branch changes, or merges. DECISIONS.md unchanged. Next: restore supported read-only Deepnote access and inspect existing run/checkpoint before resuming; independently inspect existing XAUUSD recovery artifacts without redownloading.


## Daily update — 2026-12-25 17:16 Asia/Tehran (13:46 UTC)
- Daily report: assistant-memory/daily/2026-12-25.md; created on assistant/persistent-memory-system. Commit: 8086c9e2954fb213b77ef8c254af20f2f89f72d7.
- Protocol read from docs/assistant-global-work-protocol; SHA-256 5a3f1e2da19384ebd1c331f84437d0f1e37dd315. START_HERE, README, CURRENT_STATE, DECISIONS and 2026-12-24 daily report were read from the memory branch.
- XAUUSD: Spot market closed for Christmas. Last daily close available: $3,636.74/oz on 24 Dec; GoldSpotPrice page checked 25 Dec 12:23 UTC. Reuters 24 Dec intraday quote $3,652.03 at 10:10 UTC is a distinct earlier snapshot. Swiftedge's $3,641.67 at 11:20 UTC on 25 Dec is a separate gold perpetual, not LiteFinance Spot. DXY 106.1095 is TradingEconomics' 25 Dec observation; Investing last session close 24 Dec 106.06. US 10Y ~5.04% / 2Y 4.85% from secondary 24 Dec close snapshot, exact quote time not specified. No six-timeframe broker OHLC or annotated chart; all technical indicators and ICT levels unverified; NO TRADE.
- Iran: Friday 4 Dey / 25 Dec, stock market closed. Latest index snapshot remains historical (2 Dey: TEDPIX 10,419,889; equal-weight 3,290,925), not a live quote. AlanChand 25 Dec 15:30 Tehran: 18k gold 248,464,800 IRR/g (=24,846,480 toman), Emami 2.53bn IRR (=253m toman), reported bubbles −2.40% gold and +1.70% coin. DolarChand 08:15 Tehran gave 18k 24,830,320 toman; distinct timestamp. Fund market closed; latest verifiable Ravindex snapshots include Tavan and Daruno on 21 Dec; no fresh synchronized NAV/price for all five. User nominal allocations total 14m toman; no personal P/L without units/cost basis.
- Crypto: CoinGecko historical pages on 25 Dec show BTC $49,486.66 and ETH $1,557.81, with 24h volumes $36.27B and $11.87B; Coinlib's 25 Dec snapshot differs materially (BTC $50,463.86, ETH $1,617.26), so venue/timestamp mismatch retained, not averaged. CoinGecko-derived market recap at 00:05 UTC reported total market cap $1.82T and BTC dominance 54.4%. No synchronized single-venue multi-timeframe OHLC or verified funding/OI/liquidations across 20 eligible assets; NO TRADE.
- Research: XAUUSD-HSSD remains architecture/hypothesis only; no new backtest or OOS statistics. Iran equities remains INCOMPLETE / NOT BACKTEST READY. A fresh Deepnote list_projects call returned FORBIDDEN: Your workspace plan doesn't include API v2; live project/run/manifest/checkpoint UNKNOWN. Last stored progress snapshot (2,610/7,498 terminal; 4,888 pending) is historical only. No duplicate run, paid upgrade or data mutation. Crypto pipeline NOT_STARTED until Iran pipeline is operational and verified.
- No new backtest: fresh N, expectancy, PF, drawdown, MAE/MFE, costs and OOS metrics are unavailable for all three markets. Sunday historical experiment is not due today (Friday; next Sunday 27 Dec).
- No raw-data changes, large downloads, payments, paid upgrade, main writes or merges. DECISIONS.md unchanged. Next: restore supported Deepnote read-only access, inspect existing run/manifest before any resume; keep XAUUSD work read-only until full archive validation; start crypto only after Iran pipeline passes its gates.


## Daily update — 2026-12-26 17:07 Asia/Tehran (13:37 UTC)
- Daily report: assistant-memory/daily/2026-12-26.md; created on assistant/persistent-memory-system. Commit: 1e03146224d297004dbcfbfb01078bada2141022.
- Protocol read from docs/assistant-global-work-protocol/docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md; START_HERE, README, CURRENT_STATE, DECISIONS and latest daily note 2026-12-25 were read from the memory branch.
- XAUUSD: spot market not open/usable for Saturday Boxing Day session; local gold reference $3,636.85/oz at 16:20 Tehran is not LiteFinance execution. Separate Swiftedge Gold perpetual $3,642.77 at 12:07 UTC is not Spot. DXY last close 106.06 on 24 Dec; US 10Y last reported ~5.03%; no live six-timeframe broker OHLC/chart; NO TRADE.
- Iran: TSETMC/Fundai last trading day 26 Dec: TEDPIX 10,809,176 (+3.74%), equal-weight 3,399,263 (+3.29%). Tindex breadth broadly positive but detailed net retail flow snapshots conflict materially; no stock pick. 18k gold 247,241,300 IRR (24,724,130 toman) at AlanChand 16:20 Tehran; Emami coin 2,495,000,000 IRR at 15:40, separate timestamp. Fund snapshots on 5 Dey: Atlas close 255,684 IRR / redemption NAV 247,814; Tavan 143,150 / NAV 141,104; Daruno close 63,506 / NAV 61,005; Ayar close 653,050 but latest NAV available from 21 Dec; Avand close 33,111 and NAV not available. Personal portfolio value/P&L not calculated.
- Crypto: CoinGecko-derived snapshot 12:53 UTC BTC ~$49,222, ETH ~$1,572; total market cap ~$1.79T, BTC dominance ~55.3%. CoinGecko historical pages report variable live snapshots and daily volume BTC ~$27.07B, ETH ~$8.48B; no close for 26 Dec yet. Preliminary 20-asset market-cap universe listed, but no same-venue depth/OHLC/derivatives confirmation; NO TRADE.
- Iran equities pipeline remains INCOMPLETE / NOT BACKTEST READY. Fresh Deepnote list_projects failed with exact error FORBIDDEN: Your workspace plan doesn't include API v2; live project/run/manifest/checkpoint UNKNOWN. Last stored progress snapshot (2,610/7,498 terminal; 4,888 pending) is historical only. No duplicate run, paid upgrade or data mutation.
- XAUUSD-HSSD remains architecture/hypothesis only; no new backtests. Crypto pipeline NOT_STARTED pending Iran pipeline verification. No fresh N, expectancy, PF, drawdown, MAE/MFE, cost or OOS statistics for any market.
- Sunday historical study is due 27 Dec; no study/backtest was run today (Saturday). If validated OHLC and runtime remain unavailable tomorrow, report BLOCKED rather than invent results.
- No raw-data writes, large downloads, payments, paid upgrade, main writes or merges. DECISIONS.md unchanged.

## Daily update — 2026-12-27 16:42 Asia/Tehran (13:12 UTC)
- Daily report: assistant-memory/daily/2026-12-27.md; committed to edc57b5bab56cede1e052d6f5cef934e861450d2 on assistant/persistent-memory-system.
- Fresh protocol read from docs/assistant-global-work-protocol/docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md. START_HERE, README, CURRENT_STATE, DECISIONS and latest daily note 2026-12-26 read from memory branch.
- XAUUSD: Spot market not open at report time; FX Leaders 27 Dec last weekly close $3,636.35, pivot/support $3,598 and resistance $3,702; spot reopening expected 23:00 UTC / 02:30 Tehran Monday per that source. DXY last close 106.06 on 24 Dec; WSJ 10Y last 5.020% after intraday 5.032%, and Nov core PCE 3.4% y/y. Fed minutes Dec 30 14:00 ET = 22:30 Tehran. RM Intelligence secondary indicators: SMA20 3,686.91, SMA50 3,834.64, RSI14 37.9, ATR14 89.41; its prior close $3,604.22 conflicts with FX Leaders' $3,636.35. No synchronized LiteFinance OHLC/chart; W1/D1/H4/H1/M15/M5 execution structure and ICT levels unverified; NO TRADE.
- Iran market: Fundai/TSETMC Dec 27 TEDPIX 10,939,349 (+1.20%), equal-weight 3,447,576 (+1.42%). Fundai market map: 581 up, 309 down, 9 unchanged among 899 traded; publishing/printing +5.0%, petroleum products/coke/nuclear fuel -4.3%. No stock selected due incomplete reconciled money flow and single-symbol technical evidence.
- Iran gold: AlanChand 15:50 Tehran 18k 246,964,300 IRR/g (=24,696,430 toman), Emami 2,490,000,000 IRR (=249m toman), bubbles -1.74% and +1.38%; timestamps/other provider differences retained.
- Funds: Atlas close 259,747 IRR, redemption NAV 250,177 IRR (+3.82% premium); Tavan 142,394/142,854 IRR (-0.32%) but Fundai sector page lists a conflicting Tavan quote; Ayar 652,925/661,202 IRR (-1.25%); Daruno last 63,506 IRR (26 Dec), Avand 33,111 IRR (26 Dec), NAV not recovered. 1m returns reported: Atlas +21.7%, Tavan +37.3%, Ayar -8.9%, Daruno +25.7%, Avand +2.7%. User allocations total 14m toman; no personal P/L without units/cost basis.
- Crypto: CoinDesk CC 12:05 UTC BTC $49,914 (+1.31% 24h, +7.90% 7d; $12.8B volume), ETH $1,597 (+1.41%, +3.33%; $3.9B volume). Investpig 12:04 UTC total market cap $1.81T, volume $29.48B, BTC dominance 55.5%; cross-provider timestamps retained. Top-20 market-cap universe screened (stable/wrapped excluded), but not venue-specific execution/liquidity screening. No synchronized OHLC/derivatives confirmation; NO TRADE.
- Sunday research: GitHub release metadata revealed historical fixed-baseline 21m backtest (2025-03..2026-11): 208 trades, win rate 29.33%, expectancy -0.1202R, PF 0.8299, net -25R, max DD -41R. Separate incomplete 10y run: 1,285 trades, net -196R, 8 months missing/FAIL. These are existing release results, not a fresh run today. MAE/MFE, detailed costs and OOS metrics not in release summary. No 258MB archive download or fresh backtest run.
- Raw archive release 17 Dec lists 283 months / 566 BID-ASK files / 10,364,649 rows each side, archive SHA256 7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334; remaining data limitations include 127 incomplete expected-open months per side, 812 unclassified gap runs / 697,020 missing minutes per side, pre-2011 session provenance unknown and 17 zero-volume non-flat rows per side in 2015-07.
- Deepnote live list_projects(nameContains=Iran Market Data Extraction QA) failed this run with exact FORBIDDEN: workspace plan doesn't include API v2; live project/run/manifest/checkpoint UNKNOWN. Last stored progress 2,610/7,498 terminal (34.8%) remains historical only. No duplicate run, paid upgrade or data mutation.
- Crypto pipeline NOT_STARTED pending Iran pipeline verification. No new durable method decision; DECISIONS.md unchanged. No raw-data mutation, large download, payment, paid upgrade, main write or merge.


## Daily update — 2026-12-28 17:10 Asia/Tehran (13:40 UTC)
- Daily report: assistant-memory/daily/2026-12-28.md; created on assistant/persistent-memory-system. Initial commit: 9ff7ff05688973158e0bc31701220e0b09341eb0.
- Protocol read at task start and checked again before stopping. START_HERE, README, CURRENT_STATE, DECISIONS and latest daily note 2026-12-27 were read from the memory branch.
- XAUUSD: Reuters 28 Dec 11:56 UTC Spot $3,596.64/oz (-1.2%); DXY +0.3% in same Reuters report (numeric index not supplied); FedWatch Jan hike probability 83%. Mitrade reports US 10Y above 5.03%, but exact yield quote time unavailable. FOMC minutes scheduled Dec 30 14:00 ET = 22:30 Tehran. No synchronized LiteFinance W1/D1/H4/H1/M15/M5 OHLC or annotated chart; technical indicators, PDH/PDL/PWH/PWL, session extremes and ICT structure remain unverified; NO TRADE.
- Iran equities: Nabzebourse Dec 28 12:48 Tehran: TEDPIX 11,197,100 (+2.3566%), equal-weight 3,520,150 (+2.1056%), Farabourse 107,120 (+2.305%), 85.4T toman retail trade value, +10.9T net retail inflow, 734 positive/217 negative; oil group +6.8T net inflow. Another source reports 81% positive vs Nabzebourse 77%; discrepancy retained. No individual stock selected.
- Iran gold: Donyaye Eghtesad Dec 28 14:48 Tehran 18k gold 24,643,400 toman/g; Irasin 11:10 snapshot 24,525,700; Tabnak 12:41 Emami coin 248.7m toman. Different timestamps/sources not combined.
- Funds (rial quotes divided by 10 to toman): Atlas latest 26,598.4 / close 26,366.7 toman at 16:51, NAV unavailable, retail flow +255.8bn; Tavan latest 14,234.9 / close 14,330.5 and NAV 14,911.8 at 12:54, reported discount ~3.9%, retail flow -112.2bn; Ayar latest 65,467.9 / close 65,234.5, NAV 66,596.4 at 15:49, discount -1.69%, retail flow -214.2bn; Daruno latest 6,793.7 / close 6,742.1, NAV 6,514.5 at 16:32, premium +3.49%, retail flow +77.8bn; Avand latest/close 3,318.4, NAV 3,317.2 at 16:17, premium +0.04%, retail flow +254.9bn. User nominal allocations remain 14m toman; no personal P/L without units and cost basis.
- Crypto: CUNEX/CoinMarketCap-Coinranking Dec 28 12:31 UTC BTC $48,164.31 (-3.37%), ETH $1,531.77 (-3.87%), total cap $1.75T, 24h volume $46.96B, BTC dominance 55.4%. Binance BTC snapshot 13:09 UTC $48,296.21, 24h -3.03%, venue-specific. Top-20 screen used market-cap ranking plus volume; LEO and Canton excluded for thin reported volume and SUI/TAO added. No single-venue multi-timeframe OHLC or reconciled derivatives data; NO TRADE.
- XAUUSD existing 21m baseline artifact remains negative: N=208, WR=29.33%, expectancy -0.1202R, PF=0.8299, net -25R, max DD -41R; no rerun today. 10y artifact N=1,285, net -196R, 8 months missing/FAIL. MAE/MFE, detailed costs and OOS not in summary. ICT Sweep→Displacement→FVG/OB Retest remains HYPOTHESIS, not validated.
- Deepnote live list_projects(nameContains=Iran Market Data Extraction QA) again failed with exact FORBIDDEN: Your workspace plan doesn't include API v2. Live project/run/manifest/checkpoint UNKNOWN. Last stored progress 2,610/7,498 terminal (34.8%) and 4,888 pending is historical only. No duplicate run, paid upgrade or data mutation.
- Crypto pipeline NOT_STARTED pending Iran pipeline verification. No new durable method decision; DECISIONS.md unchanged.
- No raw-data mutation, large download, payment, paid upgrade, main-branch write or merge. Next: restore supported read-only Deepnote access, inspect existing run/manifest/checkpoint before resuming; continue XAUUSD work read-only until candle archive is validated.


## Daily update — 2026-12-29 17:05 Asia/Tehran (13:35 UTC)
- Daily report saved: assistant-memory/daily/2026-12-29.md. Commit: a485ccf7492860aaaf3940014ec05900038116a8; independent read-back pending in this run.
- XAUUSD: Reuters 29 Dec Spot snapshot $3,590.78/oz (quote clock not in retrieved snippet); ForexR snapshot 06:15 UTC $3,615.63, ATR14 88.86, PDH/PDL 3,644.06/3,581.64, D1 EMA20/50/200 3,678.76/3,806.36/4,232.71, RSI14 40.6. DXY Investing 106.37 at 11:55:01; US10Y 5.097% at 11:44:51. FOMC Minutes 30 Dec 14:00 ET = 22:30 Tehran. No synchronized LiteFinance OHLC/chart; W1/H4/H1/M15/M5 structure and ICT levels unverified; NO TRADE.
- Iran market close 8 Dey: TEDPIX 11,606,063 (+3.65%), equal-weight 3,625,114 (+2.98%), net retail inflow 11.313T toman, 843 positive/80 negative, 517 buy queues/9 sell queues; source also reports retail sell ticket average above buy average. No individual stock selected. 18k gold 25,243,550 toman/g at 15:45 Tehran; Emami coin 254m toman; reported bubbles -0.04% and +2.93%.
- Funds: Atlas 27,685 toman / NAV 26,595.4 / +2.71% premium / +283.1bn retail flow (15:39); Tavan 14,582.5 / 15,850.8 / -8.3% / +35.4bn (13:23); Ayar 67,136 / 68,078 / -1.38% / +173.43bn (15:12); Daruno 7,079.2 / 6,701.2 / +5.64% / +29.6bn (10:03); Avand 3,322.1 / 3,324.8 / -0.08% / -433.7bn (15:53). Prices/NAV are timestamped, not fully synchronized; no personal P/L without units and cost basis.
- Crypto CoinDesk CC/CoinGecko 13:33 UTC: BTC $48,198 (-0.79% 24h, +6.81% 7d); ETH $1,546 (+0.46%, +5.54%); total cap $1.79T, volume $50.1B, BTC dominance 54.2%, Fear & Greed 12. 20 liquid non-stable/non-wrapped assets screened by market-cap rank and reported volume. No common-venue OHLC or synchronized funding/OI/liquidations; NO TRADE.
- XAUUSD baseline result remains prior artifact only: N=208, WR=29.33%, expectancy -0.1202R, PF 0.8299, net -25R, max DD -41R; no rerun. Ten-year artifact N=1,285, net -196R, 8 months missing/FAIL. MAE/MFE, detailed costs and OOS unavailable in summary. ICT Sweep→Displacement→FVG/OB Retest remains HYPOTHESIS.
- Deepnote list_projects(nameContains="بورس") was attempted on 2026-12-29 and returned FORBIDDEN: Your workspace plan doesn't include API v2. Live run/manifest/checkpoint UNKNOWN. Historical snapshot 2,610/7,498 (34.8%) is not current. No duplicate run, paid upgrade or data mutation. Iran pipeline INCOMPLETE / NOT BACKTEST READY; crypto pipeline NOT_STARTED pending Iran verification.
- No DECISIONS.md change: no new durable research-method decision. No raw-data mutation, large download, payment, paid upgrade, main-branch write or merge. Next: restore supported read-only Deepnote access, inspect existing run/manifest/checkpoint before resuming, then finish pipeline QA and read-back.
