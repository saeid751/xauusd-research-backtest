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

## Iran Equities Experiments (Planned)

The following 15 setups are specified but not yet tested. See `research-hub/iran-equities-setups.md` for full specifications.

| Experiment ID | Setup | Family | Priority | Status |
|---|---|---|---|---|
| IR-S01 | Relative Strength + 52 Week High | Momentum | 1 | TESTED (loser): 20513 sig, 34.0% WR, -1.83% avg, PF 0.59 |
| IR-S02 | Volatility Contraction Pattern (VCP) | Price Action | 2 | TESTED (winner): 844 sig, 69.0% WR, +6.78% avg, PF 5.83 |
| IR-S03 | Persistent Real Money Inflow | Tape Reading | 3 | TESTED (loser): 9417 sig, 31.3% WR, -1.03% avg, PF 0.65 |
| IR-S04 | Abnormal Volume at Support | Volume/Price | 4 | TESTED (winner): 4763 sig, 50.6% WR, +1.56% avg, PF 1.88 |
| IR-S05 | Abnormal Buyer Power | Tape Reading | 5 | TESTED (marginal): 89659 sig, 41.3% WR, +0.24% avg, PF 1.07 |
| IR-S06 | Fundamental Acceleration | Fundamental | 6 | NOT_RUN (no fundamental data) |
| IR-S07 | Post Earnings Announcement Drift | Event-driven | 7 | NOT_RUN (no earnings data) |
| IR-S08 | Sector Rotation + Relative Strength | Industry/Momentum | 8 | TESTED (winner): 52925 sig, 49.0% WR, +1.64% avg, PF 1.49 |
| IR-S09 | Industry Lagging Stock | Industry/Value | 9 | NOT_RUN (no fundamental data) |
| IR-S10 | Sell Queue Absorption | Order Flow | 10 | NOT_RUN (no sell-queue history) |
| IR-S11 | First Pullback After Breakout | Price Action | 11 | NOT_RUN (no qualifying signals) |
| IR-S12 | Float Turnover Breakout | Volume/Liquidity | 12 | TESTED (winner): 17399 sig, 50.4% WR, +1.91% avg, PF 1.58 |
| IR-S13 | Value + Momentum | Fundamental/Momentum | 13 | NOT_RUN (no fundamental data) |
| IR-S14 | Selling Pressure Exhaustion | Tape Reading | 14 | NOT_RUN (no money-flow history) |
| IR-S15 | Long Base Breakout | Price Action | 15 | TESTED (winner): 2482 sig, 48.9% WR, +1.19% avg, PF 1.58 |
| IR-OIE | Options-Insured Equity (OIE) v0.1 | Derivatives / Risk Mgmt | 16 | NOT_RUN (no historical option/warrant chain data; NOT_VALIDATED) |

### Additional Research Components (Planned)

| Component | Description | Status |
|---|---|---|
| IR-MR | Iranian Market Regime Index (0-100) | PLANNED |
| IR-SM | Smart Money Research Model (7 factors, 8 states) | PLANNED |
| IR-RANK | Multi-Factor Ranking Model (0-100 score) | PLANNED |
| IR-FILTER | Statistical Filter Analysis Engine (P, Lift, IC) | PLANNED |
| IR-GROWTH | Growth Event Discovery (G01-G12) | PLANNED |
| IR-ML | Machine Learning (growth/risk/ranking models) | PLANNED |

**Data gate:** All Iran equities experiments are blocked until historical data is obtained and audited. See `research-hub/iran-equities-research-proposal.md` Section 18 for data requirements.

## XAUUSD Cost-Aware Edge Experiments (2026-12-31)

Dataset: Dukascopy `XAUUSD_RESEARCH_CLEAN_V2` (142 PASS months, Bid+Ask M1, 2011-05..2026-11). Execution: long entry Ask, short entry Bid, exits opposite side; structural stop; SL-first ambiguity; cooldown; block bootstrap; matched random entry. Prior experiment results are preserved; these are new versions and do not overwrite prior verdicts.

| Experiment ID | Setup | Timeframe | Status | Key result |
|---|---|---|---|---|
| XAU-EDGE-M5-EXP0001 | 7 PA families x 2 directions x 3 targets (PDH/PDL sweep, range20 sweep, compression breakout, trend pullback, NY ORB, Donchian-20, range MR) | M5 | NOT_APPROVED | 42 hypotheses; 0 positive in all PAST+DEV+VAL; mean spread cost 0.291R; gross mid expectancy ~0; only NY_ORB LONG 3R positive DEV & VAL but negative PAST & TEST |
| XAU-EDGE-H1-EXP0001 | 7 PA families x 2 directions x 3 targets | H1 | NOT_APPROVED | Only range_mr LONG 2R positive DEV (+0.146R, n=124) and VAL (+0.080R, n=66) but negative PAST (-0.042R); not robust |
| XAU-EDGE-HTF-EXP0001 | 6 families (Donchian20/55, EMA cross, trend pullback, compression breakout, range MR) x 2 directions x 3 targets | H4 / D1 | CANDIDATE_ONLY / NOT_APPROVED | H4 trend-pullback LONG 3R: 426 trades, +0.234R net, PF 1.40, p=0.0098 raw; fails matched random-entry benchmark (local p 0.35-0.76), falls to ~0 in PAST, fails multiple-testing correction. D1 Donchian-20 LONG 2R: 113 trades, +0.312R net, PF 1.67, p=0.0116 raw; parameter-stable across 18 variants, but fails matched random-entry benchmark (local p 0.37-0.78); single-position portfolio CAGR ~0.8%, maxDD -4.0% (2011-2026) |
| XAU-EDGE-VAL-EXP0001 | Candidate validation (H4 trend pullback, D1 Donchian long) | H4 / D1 | NOT_VALIDATED | 2025-2026 was accidentally exposed in exploratory output; treated as post-discovery confirmation, not virgin lockbox. No setup approved. |

Report: `research-hub/xauusd-edge-2026-12-31/XAUUSD_EDGE_REVIEW_AND_RESULTS_2026-12-31_FA.md`. Scripts: `scripts/xauusd_edge/`.

## XAUUSD Plan A / AI-Opinion Prior Results (2026-12-31, preserved)

Prior branches already tested 321 + 33 = 354 family/target hypotheses on LiteFinance BID-only data (2016-2024): 0/354 Holm-significant; only YTC trend-pullback 2R/3R survived Romano-Wolf but failed DSR/PBO and VAL cost stress; no approved setup. Those results remain unchanged and were not repeated.