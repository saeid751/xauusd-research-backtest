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
- 2026-12-15: Implemented G4 simulator v2 and 20 hand-computed unit tests; test suite PASS, but only synthetic fixtures were used. This is not a market-data backtest or profitability test. See [G4 simulator v2 report](simulator/G4_SIMULATOR_V2_REPORT.md). Remaining gates: independent second implementation, portfolio-level sequencing, broker-specific cost/fill calibration, and integration with audited data.

- 2026-12-15: User requested that the G4 v2 implementation be preserved while they collect additional independent reviewer opinions; completion is intentionally deferred until those opinions arrive. Baseline and resume instructions are recorded in [G4 v2 review checkpoint](simulator/G4_V2_REVIEW_CHECKPOINT.md). Do not restart or certify v2 prematurely.

- 2026-12-15: Second independent XAUUSD discovery protocol received and preserved at [reviewer 2](method-reviews/2026-12-15-independent-reviewer-2.md). It proposes ATR-normalized Close Matrix Profile discovery, staged OHLC validation, BH/White RC/SPA, stationary bootstrap, signal-block nulls, and Triple Barrier/uniqueness methods. Technical caveats and preliminary dispositions are recorded. No simulator code changed; awaiting further reviewer opinions before consolidation.

- 2026-12-15: Third independent protocol review received. Intake: [reviewer 3](method-reviews/2026-12-15-independent-reviewer-3.md). Six-layer L0–L5 architecture and episode/portfolio-level evaluation retained as candidates. Material code findings include PSR denominator missing square root, uncalibrated unit-scale expected-max-Sharpe, noncanonical/underspecified PBO ratio, unstable WFE gate, and G5 helpers that are not CPCV/path bootstrap. G4 remains unchanged pending all reviewer opinions.

- 2026-12-15: Fourth independent PRISM report reviewed (501-line attachment). Intake: [reviewer 4 PRISM audit](method-reviews/2026-12-15-independent-reviewer-4-prism.md). Key unresolved issues: Lockbox archive completeness, quote-side spread double counting, DST-aware session definitions, MinBTL arithmetic, iid power approximation, and threshold conflicts. No backtest or G4 modification.

- 2026-12-15: Fifth independent methodology opinion received and preserved at [reviewer 5](method-reviews/2026-12-15-independent-reviewer-5.md). Main additions: explicit `available_at`, fair matched baselines, distinction between motif event-study and executable trade estimands, paired time-block bootstrap, conditional permutation nulls, and M1/tick-volume execution limitations. No code, data, or backtests changed; awaiting any remaining opinions before consolidation.

- 2026-12-15: Consolidated five independent reviewer opinions and the method-family/discovery-engine audits in [final synthesis](method-reviews/2026-12-15-consolidated-five-reviewers-final-opinion.md). Recommendation: dual parallel Close/OHLC discovery; event-study and portfolio estimands kept distinct; finite trial ledger; hierarchical multiple-testing plan; dependence-aware inference; one-shot sealed Lockbox. This is a proposed design, not an approved preregistration or performance result. Static G4 v2 review found a same-bar target-gap-then-stop reversal edge case and missing quote consistency validation; no code or data changed.
