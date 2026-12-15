# Method-family review for profitable-setup discovery

**Review date:** 2026-12-15  
**Market scope:** Primarily XAUUSD spot/OTC; cross-market transfer is not assumed.  
**Review type:** Conceptual and implementation review. This is not a performance test and does not establish profitability.  
**Status:** REVIEWED_CONCEPTUALLY; all methods remain untested on the project's locked historical sample.

## Provenance and scope

This first review records the method families previously identified from the user's supplied "Infynal" report and the user's own proposed multi-timeframe method. The original report file and the exact screener-page screenshot were not present in the repository branch during this review; therefore, this review uses the method inventory retained in the conversation, not a claim that the original document has been re-opened line by line.

The separately referenced page https://bv.emofid.com/filter/screener is an Iranian-equities screening page. It must be treated as an Iran-market tool/source, not as evidence for XAUUSD setups. Its filters, fields, and methodology require a separate page-level review before any use in the Iran-equity project.

## Executive findings

1. No named school (ICT/SMC, Elliott, Wyckoff, Gann, Fibonacci, candlesticks, or indicators) should be treated as a proven edge by reputation, visual appeal, or trader consensus.
2. The research target is not to identify the most persuasive chart narrative. It is to define deterministic, timestamp-causal rules and test whether they add net predictive/trading value over simple baselines after realistic execution costs.
3. Many named methods describe overlapping transformations of the same OHLC path. Counting several correlated labels as independent confirmations creates false confidence. We must test incremental information with ablation and conditional comparisons.
4. The strongest starting architecture is a small set of measurable primitives: trend/regime, volatility, prior-range levels, breakout/retest, swing structure, range expansion, session/time, and (only where correctly sourced) order-flow/liquidity variables.
5. The user's Elliott + divergence + oversold + volume + Fibonacci/harmonic + lower-timeframe confirmation idea is a legitimate hypothesis generator, but in its current form it is too discretionary and over-filtered to test. Each term needs an objective definition, and the complete combination must be compared against each component and simpler nested variants.
6. No profitability conclusion is possible until the XAUUSD data archive is complete and audited. Partial-data research may be used for parser tests, feature engineering, and hypothesis specification only—not final strategy selection.

## Individual method reviews

### 1. ICT / Smart Money Concepts (SMC)

**Typical components:** liquidity pools / equal highs-lows, buy-side and sell-side liquidity, sweep/stop-run, BOS/CHoCH/MSS, displacement, FVG/iFVG, order blocks, breaker/mitigation blocks, premium/discount, OTE, kill zones, PDH/PDL and session highs/lows.

**What is testable**
- Prior swing high/low breach followed by a close back inside the prior range (sweep).
- Break of a causally confirmed swing level (BOS/MSS proxy).
- Displacement measured as candle body or true range relative to rolling ATR.
- FVG defined mechanically as a three-bar non-overlap condition.
- Retest of a pre-defined zone with expiry and invalidation.
- Session windows and prior-day/week levels using explicit timezone/DST rules.

**Main weaknesses / failure modes**
- Many terms have inconsistent definitions between practitioners. Swing confirmation can introduce look-ahead if a pivot is labeled before the right-hand bars have closed.
- Order-block selection, displacement thresholds, and which liquidity pool "matters" can be selected after seeing the outcome.
- FVG and OB labels overlap with ordinary gaps, support/resistance, and impulse/pullback structures; the label itself does not imply informed institutional flow.
- Session-specific performance can be an artifact of volatility and spread seasonality.

**My assessment:** High value as a source of falsifiable price-structure hypotheses; low evidential value as a narrative package. Test primitives first, then pre-register a few combinations. Do not infer actual institutional orders from OHLC candles.

**Required tests:** Sweep alone; MSS alone; FVG alone; sweep+MSS; MSS+FVG; sweep+MSS+FVG; compare to prior-high/low false-break baseline; vary pivot confirmation and ATR thresholds only within a predeclared grid; ablate each component.

**Status:** SPECIFIABLE; not backtested.

### 2. Classical price action and chart patterns

**Typical components:** pin/engulfing/inside bars, doji, hammer/shooting star, morning/evening star, fakey, support/resistance, trendlines/channels, break-retest, false breakout, head-and-shoulders, double top/bottom, triangles, flags, pennants, wedges, cup-and-handle.

**What is testable**
- Candles as normalized body/wick/range features rather than subjective names.
- Inside bar and engulfing with exact OHLC inequalities.
- Support/resistance as rolling extrema or causally confirmed pivots.
- Breakout as close beyond a level by a volatility-scaled buffer.
- Retest as a bounded-distance revisit within a fixed number of bars.
- Pattern geometry with explicit tolerance, duration, and invalidation.

**Main weaknesses / failure modes**
- Pattern recognition is sensitive to anchor selection, scale, and tolerance.
- Candle names often discard context (trend, volatility, location) and can produce many low-quality signals.
- Trendlines and hand-drawn shapes are particularly vulnerable to hindsight.
- A pattern's apparent success can disappear after spread, slippage, and delayed confirmation.

**My assessment:** Good early baseline family because it can be expressed from OHLC and audited. Prefer numeric geometry over labels. A simple false-break/retest rule may be more robust than complex named formations.

**Required tests:** standalone candle geometry; trend-conditioned candle geometry; breakout/retest; false breakout; pattern detection with no manual anchors; compare against random-entry and simple trend-following baselines.

**Status:** SPECIFIABLE; not backtested.

### 3. Elliott Wave

**Typical components:** impulse waves 1–5, corrective waves A–B–C, wave 2/4 retracements, wave 3/5 extensions, alternation, Fibonacci relationships, multiple degrees.

**What is testable**
- A finite-state swing-sequence algorithm with confirmed pivots.
- Explicit rule set for impulse/correction classification and invalidation.
- A timestamped wave label that is only emitted after all required pivots are confirmed.
- Separate primary and alternate counts with a pre-defined scoring rule.

**Main weaknesses / failure modes**
- Multiple valid counts can coexist; analysts often relabel the count after the future path becomes visible.
- Pivot degree and wave boundaries are subjective and scale-dependent.
- The apparent precision of Fibonacci ratios can mask flexible anchor selection.
- A wave count is not a trading signal until entry, invalidation, stop, and exit are fully defined.

**My assessment:** Treat Elliott as a structured hypothesis generator, not the initial core engine. The user's wave-2/4-to-3/5 transition idea is worth testing only after objective swing detection and frozen count rules exist. Alternate counts must be retained, not silently discarded.

**Required tests:** compare a mechanical Elliott-state classifier with a non-Elliott swing/trend baseline; measure inter-annotator or parameter stability; enforce confirmation-time; test incremental value of wave labels after controlling for trend, momentum, and volatility.

**Status:** HIGH_DISCRETION_RISK; formal test requires a deterministic classifier.

### 4. Fibonacci retracements/extensions and harmonic patterns

**Typical components:** 0.382/0.5/0.618/0.786 retracements, extensions, AB=CD, Gartley, Bat, Butterfly, Crab and related ratio templates.

**What is testable**
- Anchors from confirmed swing points only.
- Predeclared ratios and tolerances.
- Confluence zones formed without using future extrema.
- Pattern completion and entry rules with a fixed maximum wait and invalidation.

**Main weaknesses / failure modes**
- Many ratios and anchor choices create a large hidden search space.
- Price naturally revisits many nearby levels; apparent reactions can be coincidence.
- Harmonic patterns are especially vulnerable to selecting pivots and tolerance after the reversal is known.
- Fibonacci levels are not independent confirmations when they are derived from the same swing structure used by Elliott or chart patterns.

**My assessment:** Test as a small, pre-registered feature set or location filter, not as proof that a reversal must occur. Compare Fibonacci levels against placebo levels and non-Fibonacci ratios.

**Required tests:** frozen anchor algorithm; small fixed ratio set; placebo ratios/shifted levels; reaction probability and net R after costs; incremental contribution beyond swing support/resistance.

**Status:** SPECIFIABLE_WITH_STRICT_CONTROLS; not backtested.

### 5. Wyckoff

**Typical components:** accumulation/distribution, trading range, spring, upthrust, sign of strength/weakness, last point of support/supply, effort-versus-result, volume spread analysis.

**What is testable**
- Range boundaries from rolling extrema or confirmed pivots.
- Spring/upthrust as false break and close back inside a range.
- Sign of strength/weakness as range expansion plus close location.
- Effort-versus-result as volume-normalized range/return, only with valid volume semantics.

**Main weaknesses / failure modes**
- Phase labels and composite-operator stories are often assigned retrospectively.
- "Cause" and "effect" are difficult to define without a fixed range-selection algorithm.
- Spot XAUUSD tick volume is feed-specific and is not consolidated global traded volume.

**My assessment:** The most promising Wyckoff elements are mechanical range and false-break structures; test these directly before testing phase narratives. Do not claim to identify a composite operator from candles.

**Required tests:** spring/upthrust rules; range breakout; range duration and volatility controls; volume features only in a separate ablation; compare with generic false-break baseline.

**Status:** PARTIALLY_SPECIFIABLE; phase labels not accepted without objective rules.

### 6. Gann

**Typical components:** geometric angles, time/price squares, cycles, date counts, price-time symmetry.

**What is testable**
- Only fixed, explicit transformations with defined origin, scale, angle, and calendar convention.
- Cycle lengths selected on development data and frozen before validation.

**Main weaknesses / failure modes**
- Results depend heavily on chart scaling, origin, and chosen angle/cycle.
- The number of plausible configurations is large, increasing data-snooping risk.
- Ex post selection of turning points makes visual demonstrations misleading.

**My assessment:** Lowest initial priority. Do not spend substantial data or engineering budget until simpler baselines and higher-measurability hypotheses have been tested. If tested, treat each angle/cycle as a parameterized feature and apply strict multiple-testing correction.

**Required tests:** pre-register a tiny configuration set; compare to placebo cycles and random origins; count all attempted configurations; report adjusted significance.

**Status:** LOW_PRIORITY; not backtested.

### 7. Technical indicators

**Typical components:** EMA/SMA, RSI/divergence, MACD, ATR, Bollinger Bands, Stochastic, ADX/DMI, CCI, Williams %R, VWAP/anchored VWAP, Parabolic SAR, Ichimoku, Donchian/Keltner, pivots.

**What is testable**
- Indicator formula, input price, lookback, warm-up, and signal timestamp fixed exactly.
- Crossovers, thresholds, slopes, and divergence defined mechanically.
- Indicators first tested as features and filters, then as complete strategies.

**Main weaknesses / failure modes**
- Most indicators are transformations of the same OHLC history and are highly correlated.
- Repeatedly optimizing lookbacks and thresholds leads to multiple-testing bias.
- Overbought/oversold is not a reversal instruction; in strong trends it can persist.
- Divergence detection requires objective pivot matching and confirmation-time.

**My assessment:** Useful for compact, reproducible features. RSI/MACD divergence and ATR/ADX regime filters deserve tests, but no indicator should be treated as independent confirmation merely because it has a different name.

**Required tests:** fixed default settings first; small pre-registered parameter neighborhood; trend/range regime splits; incremental-value ablation; compare indicator-only, price-only, and combined models.

**Status:** HIGH_PRIORITY_FOR_BASELINES; not backtested.

### 8. Momentum and trend following

**Typical components:** time-series momentum, moving-average trend, rate-of-change, breakout continuation, volatility-adjusted trend signals.

**What is testable**
- Past return over fixed horizons.
- Price versus moving average.
- Donchian/rolling high-low breakout.
- Volatility-scaled position sizing and fixed exit horizons.

**Main weaknesses / failure modes**
- Whipsaw in ranges, late entries after large moves, and sensitivity to horizon.
- Results can be dominated by a small number of large trends.
- Performance is regime-dependent and may be highly correlated across variants.

**My assessment:** Essential baseline family. It must be tested before evaluating complex ICT/Elliott combinations, because a complex setup may simply repackage trend exposure.

**Required tests:** several predeclared horizons; long/short separately; volatility normalization; trend/range regimes; turnover and cost stress; benchmark against buy/hold where appropriate and flat/no-trade baseline.

**Status:** TOP_PRIORITY_BASELINE; not backtested.

### 9. Mean reversion

**Typical components:** return reversal, Bollinger/standard-deviation extremes, RSI extremes, distance from VWAP/mean, range fade.

**What is testable**
- Z-score from rolling mean/volatility.
- Deviation from VWAP/EMA with fixed entry threshold.
- Range-bound regime filter known at signal time.
- Fixed time stop and stop-loss.

**Main weaknesses / failure modes**
- Large losses during regime transitions and strong directional moves.
- A threshold can look profitable before costs but fail under spread/slippage.
- "Oversold" can become more oversold; no reversal should be assumed.

**My assessment:** Important counter-hypothesis to trend following. It is especially useful for detecting whether a proposed reversal setup has real value or is simply an unfiltered fade.

**Required tests:** with/without regime filter; tail-loss analysis; event/news exclusions; cost stress; fixed time stops; compare to trend baseline.

**Status:** TOP_PRIORITY_BASELINE; not backtested.

### 10. Order flow, volume, and market microstructure

**Typical components:** tick volume, volume profile/POC/value area, delta/CVD, footprint, bid-ask imbalance, absorption, liquidity replenishment, depth and cancellations.

**What is testable**
- Source-specific tick-volume features and their incremental value.
- Trade-sign imbalance where trades and quotes are available.
- Order-flow imbalance (OFI) and depth-normalized features from synchronized order-book events.
- Volume profile only with a documented session, price-bin, and volume definition.

**Main weaknesses / failure modes**
- XAUUSD spot is OTC and fragmented; there is no single consolidated spot order book or universal spot volume.
- Broker tick volume is a count of quote updates or feed activity depending on provider; it is not automatically traded volume or global institutional flow.
- Futures order book data (e.g., COMEX gold futures) is a different instrument/venue and must not be silently mapped to spot XAUUSD.
- Absorption and replenishment cannot be inferred reliably from OHLC candles alone.

**My assessment:** Potentially valuable at short horizons only when genuine event-level trade/quote/depth data is available. For current XAUUSD candle archive, keep volume-derived features as feed-specific proxies and do not call them "smart money flow." A separate futures microstructure study can be considered later, with explicit basis/roll/session alignment.

**Required tests:** document feed semantics; synchronize trades and quotes; compute OFI; normalize by depth; out-of-sample predictive tests; compare with OHLC-only model; quantify venue basis and transfer failure.

**Status:** DATA_DEPENDENT; candle-only "institutional order flow" claims rejected.

### 11. Quantitative / systematic methods

**Typical components:** trend, momentum, mean reversion, breakout, volatility expansion/contraction, regime detection, clustering, statistical learning and optimization.

**What is testable**
- All features and labels with causal timestamps.
- Transparent baselines before complex machine learning.
- Time-ordered validation, purging/embargo where labels overlap, walk-forward, bootstrap confidence intervals.
- Multiple-testing and backtest-overfitting corrections.

**Main weaknesses / failure modes**
- Leakage through future-aware pivots, scaling, labels, feature selection, or overlapping windows.
- Massive parameter/model search selects lucky noise.
- Nonstationarity and regime shifts make historical fit fragile.
- A sophisticated model can hide a weak or unstable signal.

**My assessment:** This should be the evaluation framework around all other methods, not one more chart pattern. Start with interpretable logistic/linear/tree baselines and only add complexity if it improves genuinely untouched out-of-sample performance.

**Required tests:** nested chronological splits; feature/label timestamp audit; walk-forward; bootstrap; Deflated Sharpe Ratio; Probability of Backtest Overfitting; parameter stability; regime robustness; cost stress.

**Status:** CORE_RESEARCH_FRAMEWORK; formal strategy tests wait for audited data.

### 12. Fundamental and event-driven methods

**Typical components:** USD/DXY, US Treasury yields/real yields, Fed policy and communication, CPI/PCE, NFP/employment, geopolitical shocks, central-bank gold purchases, ETF flows and physical demand.

**What is testable**
- Event surprise versus consensus, not just the published value.
- Point-in-time release timestamp, revision history, and first-available data.
- Pre-event/post-event windows, volatility/liquidity states, and interaction with technical signals.
- Macro features lagged to when a trader could actually know them.

**Main weaknesses / failure modes**
- Revised macro series create look-ahead unless vintage data are used.
- Event impact is conditional on expectations and positioning; headline direction alone is insufficient.
- News timestamps, embargoes, time zones, and unscheduled headlines can be mishandled.
- Event filters can improve results by simply removing difficult trades; report both retained and excluded populations.

**My assessment:** Important context for gold, but should initially be a regime/risk overlay and event study rather than a discretionary directional narrative. Use point-in-time data only.

**Required tests:** event study by surprise quintile; real-yield/DXY regime; scheduled-event windows; pre/post volatility; incremental value over technical baseline; data-vintage audit.

**Status:** HIGH_VALUE_CONTEXT; point-in-time data required.

### 13. Session and time-based methods

**Typical components:** Asian/London/New York ranges and opens, kill zones, day-of-week, hour-of-day, PDH/PDL, PWH/PWL, PMH/PML, London breakout/fakeout, New York reversal, Silver Bullet, midnight open.

**What is testable**
- UTC timestamp mapped to named sessions with correct daylight-saving transitions.
- Prior-session high/low computed only from completed sessions.
- Range breakout, sweep, and reversal rules with fixed windows.
- Hour/day seasonality in return, volatility, spread, and signal expectancy.

**Main weaknesses / failure modes**
- Session windows can be chosen after inspecting the best-performing hours.
- DST errors shift the intended window by an hour.
- Apparent edge may be volatility or spread seasonality, not a setup-specific effect.

**My assessment:** High-priority conditioning variables for XAUUSD. Use explicit timezone conversion and test session effects before attaching branded labels such as kill zone or Silver Bullet.

**Required tests:** all-hour baseline; predeclared session definitions; DST unit tests; volatility/spread controls; compare session-only versus setup×session interaction.

**Status:** TOP_PRIORITY_CONTEXT; not backtested.

## Review of the user's proposed combined method

**User hypothesis (as retained from the conversation):**
1. Determine the dominant daily trend.
2. Identify a correction in Elliott wave 2 or 4.
3. Look for a possible transition into wave 3 or 5.
4. Require RSI/MACD divergence and/or oversold condition.
5. Assess money flow / volume.
6. Use Fibonacci, classical chart patterns, or harmonic structures.
7. Confirm entry on a lower timeframe.

**Strengths**
- Multi-timeframe structure can prevent taking every low-timeframe signal against the higher-timeframe context.
- It combines trend continuation, correction depth, momentum exhaustion, location, and entry timing.
- It can be decomposed into independently testable modules.

**Critical weaknesses to resolve**
- The current specification mixes a trend-continuation thesis (wave 3) with a late-trend/terminal thesis (wave 5). They should be separate strategy hypotheses, not pooled.
- Wave 2 and wave 4 have different structural contexts; test them separately.
- RSI/MACD divergence is often a late or noisy signal and may conflict with a strong wave-3 continuation. Test divergence as an optional feature, not a mandatory filter initially.
- "Oversold" is not equivalent to a bullish reversal; it must be conditional on regime and direction.
- "Smart money flow" is not observable from ordinary OTC spot candles. Replace it with a named, measurable feed-specific proxy or genuine futures order-flow data.
- Fibonacci/harmonic and Elliott labels share swing anchors; counting both as separate confirmations double-counts the same geometry.
- Lower-timeframe confirmation can introduce look-ahead if the higher-timeframe candle is not closed or if the entry uses an intrabar high/low that was not yet known.

**Recommended decomposition**
- H1: trend/regime state (fixed EMA slope or swing structure).
- H4/D1: correction depth and location, with causal pivots.
- Separate hypothesis A: correction-to-impulse continuation (wave-3 proxy).
- Separate hypothesis B: late-impulse exhaustion/reversal (wave-5 proxy).
- M15/M5: entry trigger (break/reclaim, sweep+close-back, or momentum resumption).
- RSI/MACD divergence: optional feature tested by ablation.
- Fibonacci: fixed ratios and algorithmic anchors; optional location feature.
- Volume: source-specific proxy only; no institutional interpretation.
- All entries/exits: executable Bid/Ask, fixed stop/target/expiry and realistic slippage.

**My initial view:** The best research value is likely in the decomposition, not in the full conjunction. The full method may become so selective that it yields too few trades, and its apparent performance may be driven by one or two components. Test each module, nested combinations, and ablations before keeping the full filter stack.

## Proposed experiment order

1. Build and verify generic baselines: trend, momentum, breakout, mean reversion, volatility and session seasonality.
2. Test objective price-action primitives: prior-level false break, breakout/retest, swing break, candle geometry.
3. Test ICT/SMC primitives separately: sweep, MSS proxy, displacement, FVG, then only a few predeclared combinations.
4. Test indicators as incremental features, not as an unbounded parameter sweep.
5. Test the user's wave-2/4 continuation and wave-5 exhaustion hypotheses separately after deterministic wave labels exist.
6. Test Fibonacci/harmonic and Wyckoff labels against placebo levels and simpler geometric baselines.
7. Test macro/event overlays with point-in-time data.
8. Test genuine order-flow features only when the correct venue-specific event data are available.
9. Evaluate all surviving hypotheses with untouched out-of-sample data, walk-forward, cost stress, confidence intervals, multiple-testing correction and PBO/DSR.

## Common acceptance standard

A candidate may move to VALIDATED only after:
- dataset and execution assumptions are audited;
- all rules are deterministic and timestamp-causal;
- no look-ahead, survivorship, or data leakage is found;
- net performance is positive after realistic spread, commission, slippage and swap assumptions;
- trade count and confidence intervals are adequate;
- untouched out-of-sample and walk-forward results remain acceptable;
- results are stable across reasonable parameter perturbations and market regimes;
- multiple-testing / selection bias is controlled;
- paper/forward validation is completed before live use.

Until then, use HYPOTHESIS, SPECIFIED, IN_PROGRESS, REJECTED, or DATA_BLOCKED; never use "profitable" as a conclusion based on visual examples or AI opinion.

## Research references

- Park, C.-H. & Irwin, S.H. (2007), What Do We Know About the Profitability of Technical Analysis?, Journal of Economic Surveys 21(4), 786–826. Review emphasizes that positive findings in parts of the literature coexist with data-snooping, ex-post rule selection, and transaction-cost problems. https://doi.org/10.1111/j.1467-6419.2007.00519.x
- Bailey, D. et al., The Probability of Backtest Overfitting. Introduces combinatorially symmetric cross-validation as a framework for estimating backtest overfitting. https://escholarship.org/uc/item/4w1110bb
- Cont, R., Kukanov, A. & Stoikov, S. (2014), The Price Impact of Order Book Events, Journal of Financial Econometrics 12(1), 47–88. Evidence on order-flow imbalance and price impact in NYSE equities; this does not establish equivalent behavior or data availability in OTC XAUUSD spot. https://doi.org/10.1093/jjfinec/nbt003

## Work log

- 2026-12-15: First conceptual review of 13 method families and the user's combined multi-timeframe hypothesis. No historical strategy backtest was run. No method is declared profitable.
- Next: retrieve/inspect the original report and exact screener page when available in the active workspace; then create one detailed, separately versioned specification per method family and register every experiment before execution.
