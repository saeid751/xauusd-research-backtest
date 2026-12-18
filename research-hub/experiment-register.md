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
## Pre-registered evaluation protocol

These are the current project-level defaults. Do not silently change them after seeing validation or lockbox results.

### Data and execution

- Instrument: XAUUSD spot.
- Canonical source: raw M1 Bid and Ask, stored in UTC; derive M5/M15/H1/H4/D1/W1 from the validated M1 source.
- Session calculations: `America/New_York` with DST; preserve the official 2026 Dukascopy break calendar and the explicit partial-M1 boundary policy.
- Execution: buy entries/exits use Ask/Bid respectively and sell entries/exits use Bid/Ask respectively. Do not add a second spread charge when Bid/Ask execution prices already include it.
- Preserve event time and confirmation time separately. No signal may use a value before it was available.
- Tick volume is not centralized global gold volume. Volume-derived features require explicit source-semantics checks.

### Risk and trade management

- Risk budget: 0.5% of equity per trade.
- Maximum concurrent positions: 1.
- Maximum entries: 2 per trading day.
- Daily stop: -2R.
- Flatten/end-of-day cutoff: 16:00 New York time.
- Stop: structural swing or order-block invalidation, constrained to 0.5–2.0 ATR.
- Targets: evaluate 1R, 2R and 3R as separately registered variants.
- News blackout: NFP, CPI and FOMC ±15 minutes; use point-in-time event timestamps.
- Session windows: London 02:00–05:00 ET and New York AM 07:00–10:00 ET.
- If stop and target are both touched within one bar and tick sequencing is unavailable, assume stop-first.
- Cost robustness: test base costs and stress multipliers 1.5x and 2.0x. Keep spread, slippage, commission and swap assumptions separate.

### Chronological splits and statistical gates

- Development: 2016-01 through 2022-12.
- Validation: 2023-01 through 2024-12.
- Lockbox: 2025-01 through 2026-11.
- Minimum OOS trades: 300.
- Expectancy: greater than 0.05R, with the confidence interval lower bound above zero.
- Stressed profit factor: `PF × 1.5 > 1.1`.
- Deflated Sharpe Ratio: at least 0.95.
- Probability of Backtest Overfitting: at most 0.25.
- Walk-Forward Efficiency: at least 0.50.
- Also report drawdown, trade distribution, exposure, holding time, regime breakdown, parameter sensitivity and multiple-testing adjustment.

### Initial experiment IDs

All entries below are **PLANNED**, not implemented, run or validated. Exact signal definitions and parameter grids must be frozen in a versioned specification before execution.

| Experiment ID | Family | First-pass question |
|---|---|---|
| BASE-TREND-001 | Trend following | Does a simple trend filter plus pullback entry survive costs and OOS testing? |
| BASE-MOM-001 | Momentum | Does a non-repainting momentum trigger add incremental expectancy? |
| BASE-BRK-001 | Breakout | Do range/Donchian breakouts have a stable edge by session and volatility regime? |
| BASE-MR-001 | Mean reversion | Are ATR-normalized extensions followed by statistically useful reversion? |
| BASE-VOL-001 | Volatility | Does volatility expansion/contraction improve entry selection rather than merely filter trades? |
| BASE-SESSION-001 | Session | Do Asian range and London/NY opening levels produce robust time-of-day effects? |
| ICT-SWEEP-001 | Liquidity sweep | Does a prior-day/week liquidity sweep followed by a close back inside predict reversal? |
| ICT-MSS-001 | Market structure | Does a confirmed, non-repainting MSS add value beyond a simple swing-break baseline? |
| ICT-FVG-001 | Fair value gap | Does a displacement-qualified FVG retracement add value after realistic execution? |
| ICT-OB-001 | Order block | Does an objectively defined last-opposing-candle zone add value beyond swing/ATR stops? |
| COMBO-SWEEP-MSS-FVG-001 | ICT combination | Does sweep + MSS + FVG outperform each component independently? |
| COMBO-HTF-LTF-001 | Multi-timeframe | Does a higher-timeframe bias improve lower-timeframe entries without excessive trade loss? |

Combination experiments must be pre-specified and run only after the relevant components have independent baselines. Report ablations so that an apparent combination edge can be attributed to its components.

## Implementation gate

The repository currently contains the data and research documentation, but no validated end-to-end strategy backtest engine. Before any profitability experiment:
1. implement deterministic, non-repainting signal definitions and a trade simulator;
2. unit-test bar construction, event timing, Bid/Ask execution, stop/target sequencing, session boundaries, risk sizing and daily limits;
3. run synthetic fixtures and known-answer tests;
4. only then run the registered experiments on the complete audited historical dataset.

## Current experiment state

- All experiment IDs above: `PLANNED`.
- Profitability backtests: `NOT_RUN`.
- Strategies marked `VALIDATED`: none.
- Current verified monthly session-only dataset coverage: 2026-05 through 2026-11. This is not a substitute for the complete development, validation and lockbox date coverage.
