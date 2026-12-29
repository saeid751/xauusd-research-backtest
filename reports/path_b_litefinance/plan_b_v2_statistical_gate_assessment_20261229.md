# Plan B v2 — consolidated execution and statistical gate report
Date: 2026-12-29

## Executive decision

**No validated or live-ready setup has been established.** Plan B v2 found a research candidate worth preserving, but it fails the predeclared selection-bias and walk-forward gates. Do not promote it to an EA, live trading, or the 2025+ lockbox.

The strongest exploratory candidate was `TREND_PULLBACK|LB20|ANY|LONG|TP3R`: M5 EMA20/EMA50 bullish pullback, long-only, stop below the setup-bar low with 0.10 prior-M1-ATR buffer, 0.5–2.0 prior-M1-ATR risk-distance gate, next M1 open at M5 close, TP 3R, and the fixed account/session rules below.

## Work completed

### 1. Methodology audit

Reviewed the earlier Plan B implementation and documented defects:
- shape matching canonicalized time-reversed and price-inverted paths together, then ranked forward returns without consistent orientation normalization;
- the earlier common signature universe used DEV and VAL jointly, contaminating VAL;
- classic swing detection discarded later same-type extremes and mixed non-breakout pattern rows with executable breakout outcomes;
- the strict M30→M5→M1 conjunction required three independent same-direction breakouts instead of higher-timeframe context + mid-timeframe setup + lower-timeframe trigger;
- previous structural replay lacked account-wide position/risk constraints and used BID-only fills.

Report: [plan_b_methodology_audit_20261229.md](plan_b_methodology_audit_20261229.md)

### 2. Regime/setup/trigger v2

Workflow run: [52594084359](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52594084359)  
Artifact ID: 18176039740  
Artifact ZIP SHA-256: `17efa088ff2cf3db2ae16e67d74493c24e531415aced39785859cdd21141b58d`

- LiteFinance XAUUSD_l source archive: 79,310,569 bytes; SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- 108 M1 source months, 2016-01 through 2024-12; 3,211,071 unique M1 rows.
- 640,570 complete M5 bars and 104,711 complete M30 bars.
- 392,633 causal setup events; no synthetic/fill-forward bars.
- 63 unique predeclared candidates; 10 selected using DEV only.
- Trend-pullback lookback duplication was found and removed; final candidate universe has zero duplicate candidate IDs.
- The final artifact contains 11 files; all 10 files listed in its output manifest passed byte-count and SHA-256 read-back.

The top both-direction candidate had 1,004 VAL trades, expectancy +0.09394R, PF 1.12936, and block-bootstrap 95% LCB +0.00544R. It was sensitive to hypothetical friction: at 0.05R per trade, expectancy fell to +0.04394R and LCB to -0.04456R. This was not an accepted setup.

### 3. Directional robustness

Workflow run: [52597233677](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52597233677)  
Artifact ID: 18176867109  
Artifact ZIP SHA-256: `4ad85ca048793dc8c6f03a6f09578cb7b93e34429f755cd65654d0f02f4ce25e`

- LONG and SHORT were separate candidates across 126 variants.
- Selection and freezing were performed on DEV only.
- The top-10 DEV list contained `TREND_PULLBACK|LB20|ANY|LONG|TP3R`.
- Its VAL replay showed 698 trades, 30.23% win rate, +0.20916R expectancy, PF 1.29974, net +145.99R, max drawdown -22R, and bootstrap 95% LCB +0.09985R.
- Hypothetical costs: at 0.02R/trade expectancy +0.18916R / LCB +0.07985R; at 0.05R expectancy +0.15916R / LCB +0.04985R; at 0.10R expectancy +0.10916R / LCB -0.00015R.
- VAL yearly: 2023 +0.28996R (338 trades, PF 1.428); 2024 +0.13329R (360 trades, PF 1.186), but the 2024 bootstrap LCB was negative (-0.02232R).

**Important selection caveat:** the decision to split LONG and SHORT was motivated by examining the first v2 VAL side diagnostics. Although the directional candidate list was ranked on DEV, the hypothesis refinement itself was informed by prior VAL observations. Therefore the directional VAL result is exploratory, not a pristine confirmatory holdout. Do not describe the +0.209R as independent proof.

### 4. DEV-only DSR / PBO / WFE audit

Workflow run: [52599696013](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52599696013)  
Artifact ID: 18177489837  
Artifact ZIP SHA-256: `ca973d301941a646336157e981143a4ca01e6994ec3174b195d76599ca711fe6`

This stage extracted only 84 monthly M1 files for 2016–2022. It did not load or use 2023–2024 VAL or 2025+ lockbox.

| Gate | Result | Threshold | Status |
|---|---:|---:|---|
| DSR, 126 variants | 0.532 | >=0.95 | FAIL |
| CSCV PBO, 14 half-year blocks / 3,432 splits | 0.622 | <=0.25 | FAIL |
| Expanding WFO mean ratio | 0.304 | >=0.50 | FAIL |

For the frozen long-only target:
- DEV trades: 2,366; expectancy +0.09906R; PF 1.13603; net +234.37R; max drawdown -80.08R; block-bootstrap LCB +0.03734R.
- DEV yearly expectancy: 2016 -0.14351R; 2017 +0.18501R; 2018 +0.32954R; 2019 +0.30055R; 2020 +0.00197R; 2021 +0.06693R; 2022 -0.00849R.
- Fixed-candidate expanding OOS/IS fold ratios: 2019 2.579; 2020 0.012; 2021 0.531; 2022 -0.073. The mean is not a substitute for fold stability.
- In the selection-adjusted expanding universe WFO, two of four test years were negative and mean WFE was 0.304.

The DSR, PBO and WFE failures override the attractive VAL headline. The strategy is not accepted.

## Fixed execution controls used in v2

- Entry: exact next M1 open at the M5 close timestamp; otherwise skip.
- Sessions: 02:00–05:00 and 07:00–10:00 America/New_York.
- Stop: setup structural anchor +/- 0.10 prior M1 ATR; risk distance 0.5–2.0 prior M1 ATR.
- TP variants: separate 1R, 2R, 3R hypotheses.
- One account-wide position; max two trades per NY day; daily stop -2R.
- Forced exit 16:00 New York; max hold 240 M1 bars; stop-first on same-bar stop/target.

## Unresolved execution/data limitations

- Source is single-quote BID OHLC; paired ASK execution was not modeled.
- Actual spread, slippage, commissions, swap, tick-level fills and broker-specific volume rounding were not modeled.
- NFP/CPI/FOMC blackout was not applied because a verified historical event calendar was not included.
- 0.02R/0.05R/0.10R are hypothetical cost stresses, not measured LiteFinance costs.
- The v2 run is an exploratory 2016–2024 research slice, not a full historical data-completion or broker-execution certification.
- No lockbox data from 2025-01 onward was loaded or used.

## Next research direction

The current M5 EMA pullback is too regime-sensitive. The next controlled hypothesis should add a causal H1/H4 regime context to M5 setups, with the entire candidate grid and selection fixed before validation. Use DEV-only nested walk-forward, DSR, CSCV PBO and WFE as gates. Do not reuse the already-inspected 2023–2024 VAL as a clean holdout. Keep 2025+ lockbox untouched unless a candidate first passes all DEV statistical gates and realistic cost/execution requirements.

## Repository safety

All work is isolated on research branches. `main` was not modified or merged.
