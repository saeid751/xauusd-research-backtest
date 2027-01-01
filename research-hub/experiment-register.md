# Strategy and Experiment Register

## Purpose

Record every strategy hypothesis and experiment so results can be reproduced and failed variants are not unknowingly repeated.

## Required experiment record

Each experiment must have:
- experiment ID and date;
- market/instrument/feed and dataset version;
- strategy family and exact rules;
- timeframe(s), session and market-regime filters;
- entry, stop, exit, expiry, position sizing;
- spread, commission, slippage, funding/swap and contract assumptions;
- parameters and search range;
- development/validation/test date ranges;
- number of trades and exclusions;
- win rate, expectancy (R), profit factor, maximum drawdown, return distribution, exposure and duration;
- benchmark comparison;
- walk-forward and out-of-sample results;
- robustness and sensitivity tests;
- code commit, run ID, report path, reviewer and status.

## Strategy families to catalogue

1. ICT / liquidity / market structure: BOS, CHoCH, MSS, displacement, FVG/iFVG, order/breaker/mitigation/rejection blocks, equal highs/lows, BSL/SSL, internal/external liquidity, sweep/stop hunt, Turtle Soup, Judas Swing, AMD/Power of Three, OTE, premium/discount, equilibrium, SMT divergence, Unicorn, liquidity void.
2. Sessions and time: Asian/London/New York highs and lows, kill zones, opens, London breakout/fakeout, New York reversal, Silver Bullet, midnight open, PDH/PDL, PWH/PWL, PMH/PML, day-of-week and news windows.
3. Price action: pin bar, engulfing, inside/outside bar, doji, stars, hammer/shooting star, tweezer, fakey, support/resistance, trendline/channel, break/retest, false breakout, ranges, head-and-shoulders, double top/bottom, triangles, flags, pennants, wedges, cup-and-handle.
4. Indicators: EMA/SMA, RSI/divergence, MACD, Bollinger, ATR, Stochastic, ADX/DMI, CCI, Williams %R, VWAP/anchored VWAP, Parabolic SAR, Ichimoku, Fibonacci, pivots, Donchian, Keltner.
5. Volume/order flow: tick volume, volume profile, fixed/session profile, POC, value area, delta/CVD, footprint, absorption, climax, divergence. Only use when source semantics and reliability are documented; OTC spot volume is not centralized global volume.
6. Macro/fundamental: DXY, Treasury yields, Fed rates/speeches, CPI/PCE, NFP/employment, geopolitical events, central-bank gold purchases, ETF flows, physical demand. Every feature must use point-in-time publication/availability timestamps.
7. Quantitative/systematic: trend following, momentum, mean reversion, breakout, volatility expansion/contraction, regime detection, statistical models, clustering and carefully controlled optimization.

## Combination research

Test simple components first, then pre-specified combinations. Examples:
- sweep + MSS + FVG;
- HTF bias + LTF entry;
- PDH/PDL + Turtle Soup;
- Asian range + London sweep;
- OB + BOS + retest;
- trend filter + pullback + candle confirmation;
- VWAP + volume confirmation + breakout.

Do not brute-force every possible combination. Pre-register hypotheses and limit parameter searches to reduce selection bias.

## Acceptance gates

A strategy is not `VALIDATED` merely because its in-sample net profit is positive. Require:
- audited data and reproducible execution;
- adequate trade count and confidence intervals;
- positive expectancy after realistic costs;
- drawdown and risk within predeclared limits;
- out-of-sample performance;
- walk-forward stability;
- robustness to reasonable parameter changes;
- performance across different market regimes;
- multiple-testing / selection-bias assessment;
- paper-trading or forward validation before any live deployment.

## Initial status

No strategy is currently marked `VALIDATED`. XAUUSD data completion and audit remain the gate for profitability backtests.

## Method review log

- 2026-12-15: First conceptual review saved at [method-family review](method-reviews/2026-12-15-method-family-review.md). It covers 13 method families plus the user's Elliott/multi-timeframe proposal. This is a specification/research review only: no historical performance backtest was run and no setup is marked profitable. The original source report and exact screener screenshot were not available in the branch during this review; provenance limitation is recorded in the report.
- 2026-12-15: Seven additional discovery-engine findings saved at [critical findings addendum](method-reviews/2026-12-15-discovery-engine-critical-findings.md): unique-event counting, parallel shape-first/path-aware discovery, execution-delay stress, negative controls, path-based bootstrap, OTC volume semantics, and Validation/Lockbox governance. These are methodological requirements/hypotheses, not backtest results.
- 2026-12-15: Independent audit of the supplied 714-line protocol saved at [independent protocol audit](method-reviews/2026-12-15-independent-protocol-audit.md). The architecture is retained as a design input, but G4's execution simulator and G5/G6 statistical helper code are not approved unchanged. No data or Lockbox were accessed and no strategy was backtested.


## 2027-01-01 — LiteFinance Elliott/Fibonacci all-wave census

- Experiment ID: `LITEFINANCE_XAUUSD_ELLIOTT_FIB_ALL_WAVES_2027-01-01`.
- Feed/instrument: LiteFinance MT5 `XAUUSD_l`; source `XAUUSD_L_M1_2016-2024_DEV_VAL.csv.gz`; UTC; source SHA-256 `734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59`.
- Scope: M1/M5/M15/M30/H1/H4/D1/W1/MN1; pivot strengths 3/5/10/20 where sample permits. M1 used strengths 10/20 only; H4 3/5/10; MN1 3/5.
- Raw 3,211,071 rows; 316 impossible M1 OHLC-range rows quarantined; 4,538 spread rows >455 points excluded from execution only; raw archive unchanged.
- Aggregate across TF/strength scales (overlapping, not unique): 579,319 swing legs; 576,449 retracements; 36,697 strict 5-wave Elliott counts; 36,690 post-impulse ABC sequences.
- Wave-free retracement ratio most common broad bands at k=5: 0.786–1.0 (14.9%), 1.0–1.272 (13.1%), 0.618–0.786 (12.9%). Exact-level proximity (±0.025): 0.618 3.95%, 0.786 3.88%.
- Elliott k=5 medians: W2 retracement roughly 0.60–0.65; W3/W1 roughly 1.7–2.0; W4 retracement roughly 0.38–0.43.
- Wave-free continuation setup tested on M5 and higher: enter next bar after confirmed counter-swing; stop 0.1 ATR beyond correction pivot; TP 1R/2R/3R; historical spread applied causally (first M1 spread for entry, maximum valid spread for exit); stop-first; max 200 bars.
- Best OOS mean groups: H1 k=5 TP2 +0.207R (n=139, PF 1.35, CI95% −0.035 to +0.450); M30 k=10 TP2 +0.185R (n=138, PF 1.32, CI95% −0.054 to +0.425). Both had negative DEV expectancy; CI crosses zero. No setup marked VALIDATED.
- Divergence variants improved some sample means but CI remained across zero. Fib retracement/extension confluence produced very few executable events and no evidence of edge.
- Robustness: 5-point minimum spread applied to zero-spread bars for H1/M30/M5; the selected OOS means were effectively unchanged.
- Limitations: no tick/native Ask OHLC; event-level overlapping outcomes, not portfolio simulation; no commission/swap/session/news/daily-risk controls; 2023–2024 is not a virgin lockbox.
- Full report is split across `research-hub/elliott_fib/20270101/REPORT_FA_PART1.md` and `REPORT_FA_PART2.md`; manifest, coverage and selected TP comparison CSVs are stored alongside them. The complete local analysis bundle includes all tables and the execution script.
- Status: RESEARCH ONLY — not profitable/validated.

## 2027-01-01 — Causal Elliott + Fibonacci Retracement/Extension confluence v2

- Experiment ID: LITEFINANCE_XAUUSD_ELLIOTT_FIB_CAUSAL_CONFLUENCE_V2.
- Feed: LiteFinance MT5 XAUUSD_l; M1 source SHA-256 734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59; 2016-01 through 2024-12 UTC.
- Method: after B pivot confirmation, intersect ±0.25 ATR bands around W1/W3 retracement prices (0.382/0.5/0.618/0.786) and projected C-extension prices (0.618/1/1.272/1.618/2). C is not used to construct the zone. Entry only after C pivot confirmation, next bar open.
- Tested Elliott W2 and W4 corrections, bullish and bearish; M5/M15/M30/H1/H4/D1/W1; k=3/5/10/20 where sample permits. SL variants: 0.10 ATR beyond C, 0.25 ATR beyond C, and beyond far zone edge +0.10 ATR. TP1/TP2/TP3 are 1R/2R/3R.
- 7,536 raw overlapping events; 6,458 unique after cross-k deduplication; 67,545 raw TP/SL rows; 57,879 deduplicated trade rows.
- Best exploratory candidate: M30 W2 bullish, SL 0.10 ATR beyond C. OOS 2023-2024: TP1 n=61, expectancy +0.180R, PF 1.44, CI95% -0.069 to +0.429; TP2 +0.170R; TP3 +0.153R. DEV TP1 -0.012R; monthly block-bootstrap CI crosses zero. Not VALIDATED.
- Top M30 W2 bullish overlap pairs: 0.786/0.618 (48), 0.618/0.618 (39), 0.500/0.618 (38), 0.382/0.618 (24).
- Sensitivity: overlap tolerance 0.15/0.25/0.35 ATR; spread floor 5 points for zero-spread rows. No candidate cleared the full validation bar.
- Code SHA-256: e2e97eac05d13bddd25b1380e1ba7c93d000c19a485707e37bf07a131dddf97e. Three unit tests PASS.
- Report and compact audit files: research-hub/elliott_fib/confluence_v2_20270101/. Full local ZIP SHA-256: ed165d5c44c7a91fcf5711e770288180f15b17d31fd27d208d70cda94533774d.
- Limitations: Bid OHLC + historical spread, no native Ask/tick path, no commissions/swaps/session/news/portfolio constraints; event outcomes overlap; 2023-2024 is not a virgin lockbox.
- Status: RESEARCH ONLY — no EA/live deployment and no merge to main.


## 2027-01-01 — Elliott/Fibonacci Wave 3 and Wave 5 continuation test

- Experiment ID: LITEFINANCE_XAUUSD_ELLIOTT_FIB_WAVE3_WAVE5_V1.
- Feed: LiteFinance MT5 XAUUSD_l; M1 source SHA-256 734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59.
- Important naming correction: the earlier entry after confirmed W2/C in the W1 direction is a Wave 3 entry, not a trade in corrective Wave C. Entry after W4/C in W3 direction is a Wave 5 entry. The new test adds dedicated W3/W5 Fib extension targets.
- Causal trigger: after B confirmation, intersect ±0.25 ATR bands around W1 (W2) or W3 (W4) retracement levels 0.382/0.5/0.618/0.786 and projected corrective-A extension levels 0.618/1/1.272/1.618/2. C is not used to form the zone; enter next bar only after confirmed C is inside it.
- W3 targets from W2/C end: W1 × 1.272/1.618/2/2.618. W5 targets from W4/C end: W1 × 0.618/1/1.618; separately test 0.618×(W1+W3). SL variants 0.10 ATR behind C, 0.25 ATR behind C, or beyond far zone edge +0.10 ATR. 1R/2R/3R are benchmarks.
- 7,536 raw events; 6,458 unique events (W3 5,826; W5 632); 133,854 unique trade rows. OOS 2023-2024: W3 1,094 events; W5 124.
- Exploratory OOS: W3 M30 UP SL 0.25 ATR TP 2.618×W1: n=61, +0.256R, PF 1.32, CI95% [-0.501,+1.012], monthly block CI [-0.414,+0.906]. W3 M5 UP SL 0.10 ATR TP 2×W1: n=354, +0.100R, PF 1.13, CI [-0.178,+0.379], block CI [-0.153,+0.399]. W5 M5 DOWN zone-edge SL TP 1×W1: n=34, +0.198R, PF 1.35, CI [-0.421,+0.816], block CI [-0.364,+0.784]. All intervals include zero; none validated.
- EA source: research-hub/elliott_fib/wave3_wave5_v1/EA/ElliottFib_Wave3_Wave5_ResearchEA_v1_1.mq5; EA guide: research-hub/elliott_fib/wave3_wave5_v1/EA/README_FA.md. It has not been compiled/run in MT5; Python rule tests 5/5 pass. Session and portfolio constraints are active in EA defaults but were not applied to event-level Python results.
- Report/spec and manifest: research-hub/elliott_fib/wave3_wave5_v1/. Status RESEARCH ONLY; no merge to main.
