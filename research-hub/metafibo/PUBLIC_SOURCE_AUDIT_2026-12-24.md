# MetaFibo public-source audit — 2026-12-24 (revised)

## Scope and reproducibility

Inspected the public app shell and publicly served source on 2026-12-24:
- https://metafibo.com/app/
- https://metafibo.com/app/ma-squeeze.js
- https://metafibo.com/app/engulf.js
- https://metafibo.com/app/mf-hub.js

The public app currently labels XAUUSD as **coming soon**. Its alert scripts for MF Squeeze and MF Engulfing use Binance spot BASEUSDT candles. The main inline JavaScript nevertheless contains public routines for several analysis styles. These routines are chart-analysis engines; they do not automatically constitute validated trading strategies.

## Public style registry

The public style registry exposes these entries and rolling input windows:

| Style | Source routine | Window | Minimum bars | Status |
|---|---|---:|---:|---|
| ICT | ictAnalyze / runICT | 220 | 60 | Public algorithm; needs independent causal port and executable contract |
| SMC | smcAnalyze / runSMC | 220 | 60 | Public algorithm; needs independent causal port and executable contract |
| RTM | rtmAnalyze / runRTM | 220 | 60 | Public algorithm; needs independent causal port and executable contract |
| Volume Profile | vpRun | 220 | 60 | Public algorithm; candle-volume approximation |
| Auction Market | amtRun | 900 | 60 | Public algorithm; UTC day/20-bar blocks and candle-volume approximation |
| Wyckoff | wykRun | 300 | 70 | Public algorithm; volume-dependent chart interpretation |
| MetaFibo | mfbCalc / mfbZone / mfbTP | 300 | 30 | Public proprietary-style rule is visible; requires careful causal reconstruction |
| Al Brooks | brkRun | 200 | 60 | Public heuristic chart routine; trade rules need freezing |
| Order Flow | ofRun | 300 | 60 | Public candle-delta proxy plus live Binance trade/depth integration |
| Quant | quantRun | 300 | 60 | Public statistical analysis and in-window event study; not a full strategy backtest |
| Elliott Wave | ellRun / ellFind / ellAbc | 300 | 70 | Public automated wave-count heuristic; pivot confirmation must be causal |

The public code also includes numerous technical indicators and overlays (including OB, FVG/IFVG, market structure and liquidity sweep). Those are not automatically standalone trading systems.

## Exact public indicator logic

### MF Squeeze — ma-squeeze.js

- EMA periods: 5, 9, 13, 21, 34; recursive EMA seeded from the first close.
- ATR: simple mean of the last 14 true ranges.
- Compression: max(EMA set) - min(EMA set) <= 0.6 × ATR(14).
- Bull trigger: close > max(EMA set) + 0.5 × ATR and EMA5 > EMA9.
- Bear trigger: close < min(EMA set) - 0.5 × ATR and EMA5 < EMA9.
- Trigger requires compression within the current/previous six bars and a fresh directional trigger versus the prior bar.
- The alert scanner requests 1h, 4h and 1d Binance spot BASEUSDT candles and filters to closed candles.

### MF Engulfing — engulf.js

- Alert timeframes: 1h, 4h, 1d.
- Previous and current candles have opposite body directions.
- Current high/low engulf the previous high/low.
- Previous body > 15% of previous candle range; current body > 1.1 × previous body.
- Bullish: previous down, current up, current open <= previous close + 0.02% of previous close, and current close >= previous open. Bearish uses inverse inequalities.
- The source detects a pattern/alert; it does not define a universal executable entry, stop, target, expiry or portfolio rule.

The public MF indicator hub lists these two indicator entries. This does not mean they are the only public analysis methods in the app.

## Public analysis method details

### ICT

The public routine uses delayed-confirmation swing pivots (strength 3), BOS/CHoCH state, a dealing range, premium/discount and OTE (62–79%, midpoint 70.5%), directional FVG and order-block candidates, equal highs/lows, unswept liquidity and recent sweeps. It selects a confluence/POI and builds an entry/stop/target scenario. Historical testing must rerun the analysis on each timestamp prefix; the final chart drawing is not itself a trade log.

### SMC

The public routine uses swing strength 4, BOS/CHoCH, a dealing range and equilibrium, order blocks, FVGs, BSL/SSL liquidity, equal highs/lows and sweeps. It filters POIs by direction and premium/discount and selects a confluence candidate. It requires the same prefix-only reconstruction and frozen execution contract as ICT.

### RTM

The public routine searches for a Quasimodo (QM) pattern, derives QML and FTR zones, classifies RBR/DBR/RBD/DBD bases, and creates entry/stop/target scenarios using opposite bases and liquidity levels. A backtest must avoid treating a retrospectively identified QM pivot as known before its confirmation.

### Volume Profile

The public routine builds a price histogram from candle volume across 60 price rows over a recent window. Each candle's volume is distributed across its high-low range in proportion to price overlap. POC and a 70% value area are calculated, with smoothed HVN/LVN nodes. The source itself describes this as an approximation because candle volume is spread across the candle range rather than measured at individual traded prices.

### Auction Market Theory

The public routine groups bars into UTC calendar-day blocks for chart intervals up to four hours, or blocks of 20 bars for larger intervals. It builds a 40-row volume profile of the prior block and derives value area, POC, excess/poor extremes, initial balance, single prints, acceptance and the 80% rule. The source explicitly notes that its day grouping is UTC and candle-volume based. This differs from a fully exchange-session-aligned futures Market Profile.

### Wyckoff

The public routine searches for a compressed 28-bar range, expands the range while price remains within tolerance, and labels accumulation/distribution events (including SC, AR, ST, Spring, SOS and LPS) with phases A-E. It requires nonzero volume. Its projected targets are approximate range-height multiples; the source explicitly says full Point-and-Figure cause-and-effect counting is not implemented.

### MetaFibo

The visible source uses 4h bars for most chart timeframes and daily bars for larger timeframes, requiring at least 112 bars. It excludes the most recent 12 bars when forming its support-vote pool. The pool combines two confirmed swing-low strengths, 30/80/200-bar lows, the low of a strong bullish candle, and a 78.6% retracement level of a 150-bar range. It chooses the densest cluster with at least three votes within one ATR, derives a zone around the cluster, then searches the recent 12 bars for a sweep below the cluster followed by a close above the zone top. The visible target routine uses the recent daily low and older confirmed pivot highs with a 22.62% retracement/extension formula. This logic is publicly visible and can be ported, but the port must preserve bar-close timing and confirm pivots before use.

### Al Brooks

The public routine uses EMA20, a 30-bar path-efficiency ratio, trend/Always-In state, spikes, H1/H2 and L1/L2 pullbacks, trading ranges, failed breakouts, wedges and 20-gap-bar logic. It is a heuristic chart-analysis implementation, not a fully specified position-management system. Entry/stop/target/expiry rules must be frozen before backtesting.

### Order Flow

The public routine estimates candle delta as volume × (2 × close-location-in-range − 1), accumulates CVD, and examines swing divergence and absorption. It can also request live Binance trades and order-book depth. The source explicitly describes candle delta as approximate and says accurate analysis needs tick/footprint data. Dukascopy OTC quote-volume does not reveal aggressor-side traded volume or historical DOM, so the project dataset cannot reproduce true Order Flow. Only a clearly labeled candle-delta/quote-activity proxy is testable.

### Quantitative Analysis

The public routine calculates a 50-bar price z-score, 100-bar linear regression and R², R/S Hurst estimate, lag-1 autocorrelation, rolling volatility percentile and conditional ten-bar forward returns after |z| >= 2. Those forward returns are an in-window event study, not a complete cost-aware trading backtest. For historical simulation, features must be recalculated from each prefix and future returns used only as outcomes after the event.

### Elliott Wave

The public routine constructs ATR-threshold ZigZag pivots at 4, 3 and 2.2 ATR, searches impulse 1–5 counts and ABC corrections, and scores candidate counts using Fibonacci retracement/extension ratios. A ZigZag pivot is only known after the reversal threshold confirms it; using the eventual pivot timestamp as the signal timestamp would introduce look-ahead.

## XAUUSD data compatibility and constraints

- XAUUSD is currently marked coming soon in the MetaFibo app. The two dedicated MF alert scripts use Binance BASEUSDT endpoints; that is not the user's LiteFinance XAUUSD feed.
- The approved project dataset is XAUUSD_RESEARCH_CLEAN_V2 only: 142 PASS months, non-contiguous, 2011-05 through 2026-11; 284 Parquet files; 5,192,118 BID rows and 5,192,118 ASK rows. Its GitHub tree reports 340,632,406 bytes of Parquet data. Excluded months must not be bridged or treated as continuous.
- Dukascopy quote-volume/tick activity is not consolidated traded volume, aggressor-side volume, historical DOM or footprint. True Order Flow delta/CVD/absorption is therefore unavailable.
- Volume Profile, Auction Market and Wyckoff can only be evaluated as explicitly labeled quote-volume proxies unless a separately validated traded-volume source is supplied.
- All methods must use completed signal bars, next executable M1 Bid/Ask prices, no fill-forward, no synthetic bars, and no aggregation across missing-data intervals. The HSSD split, costs, session limits, risk rules and multiple-testing controls remain mandatory.

## Research decision and current status

1. MF Squeeze and MF Engulfing source-faithful signal detectors have been implemented with unit tests.
2. The visible MetaFibo zone/target routines (mfbZone/mfbTP) have a separate Python port. A causal wrapper emits only when the public routine's selected buy candle has just become observable; it does not enter retrospectively at that candle's close.
3. The public style families are inventoried. ICT, SMC, RTM, VP, AMT, Wyckoff, Al Brooks, Order Flow, Quant and Elliott still need separate causal strategy contracts and/or independent ports.
3. No XAUUSD historical profitability backtest has been run in this audit.
4. No method is labeled profitable. A source routine, chart scenario or unit test is not evidence of positive expectancy.
5. The large approved Parquet dataset was inspected by metadata only; it was not downloaded or loaded into this chat's compute environment.
