# Additional methodological findings — 2026-12-15

**Scope:** Follow-up extraction and interpretation of seven high-value findings from the user's supplied independent XAUUSD research-design report.
**Status:** Methodological design decisions to carry into the eventual synthesis; not empirical findings and not evidence that any trading setup is profitable.
**Relationship to prior review:** This addendum supplements `2026-12-15-method-family-review.md`. It does not replace the original report or silently amend its full methodology.

## Why this addendum exists

The seven points below were identified as especially easy to overlook when moving from a catalogue of trading methods to a reliable discovery engine. They concern not just candidate signals, but whether the discovery and evaluation process itself can generate false positives.

## 1. Count independent market events, not every correlated candle or overlapping signal

**Source-derived point:** The report argues that the statistical unit should be a unique event rather than a bar. Overlapping labels/signals can repeatedly count the same underlying price move. It proposes de-duplication and uniqueness weighting for overlapping labels.

**Project interpretation:** A run of 20 adjacent M1 signals caused by one continuous impulse must not automatically be treated as 20 independent pieces of evidence. We need an event definition, event-merging horizon, overlap map, and uniqueness weights. Report both raw trade count and effective/unique event count.

**Implementation requirements:**
- Define event start, confirmation, end/invalidation, and overlap rules before outcome inspection.
- Keep a mapping from every signal/trade to its parent event.
- Report raw (N), unique-event (N), and effective sample size separately.
- Test sensitivity to reasonable event-merging rules; do not choose the rule that produces the best result.
- Ensure confidence intervals and power calculations account for dependence.

**Caution:** Uniqueness weighting is not a magic conversion of dependent observations into independent ones. The dependence model and effective sample-size estimate must be documented.

## 2. Run shape-first and path-aware discovery as parallel tracks

**Source-derived point:** The report proposes two complementary discovery paths:
- **Shape-first:** discover recurring subsequences/motifs on Close or return series (e.g. Matrix Profile, Shapelets, SAX, constrained DTW) as hypothesis generators.
- **Path-aware:** discover structures using OHLC path information, range/ATR, close location, wick sequence, compression-to-expansion, and break/reversal order.

**Project interpretation:** A visually similar Close sequence does not guarantee equivalent tradability. Intrabar order, Bid/Ask side, and whether stop or target is reached first can change the outcome.

**Implementation requirements:**
- Keep both tracks separate in the experiment registry and compare them under the same chronological splits and cost model.
- Shape-first outputs are candidate motifs only; convert each to a causal event rule and validate on OHLC plus finer path data.
- Path-aware features must use only information available by the confirmation timestamp.
- Resolve same-bar stop/target ambiguity using M1/tick where available; otherwise use the pre-registered conservative rule.
- Compare each discovered motif against simple geometric and random/placebo controls.

## 3. Test execution delay robustness (t+1 and t+2)

**Source-derived point:** The report recommends testing whether the edge survives delayed entry. A signal that disappears after a one- or two-bar delay may be an untradeable microstructure effect or an artifact of optimistic execution.

**Project interpretation:** Entry at the signal candle's Close is not a valid default if that Close was needed to confirm the signal. The earliest executable entry must occur after confirmation, on the correct Bid/Ask side.

**Implementation requirements:**
- Baseline entry: first executable quote after `tconfirm`.
- Additional pre-registered variants: one and two full bars of delay on the signal timeframe.
- Recalculate fills, stop distance, target distance, costs, and expiry for each delayed entry; do not merely shift P&L labels.
- Report expectancy, trade count, slippage sensitivity, and confidence intervals at each delay.
- A candidate that only works at an impossible or highly fragile fill must not pass validation.

## 4. Add negative controls to test the discovery engine itself

**Source-derived point:** The report calls for negative controls, including synthetic/no-predictive-power data that preserve important time-series properties such as autocorrelation and volatility clustering. If the discovery procedure repeatedly finds apparently profitable patterns in such controls, the process is overfitting noise.

**Project interpretation:** It is not enough to test whether a candidate strategy beats a benchmark. We must also test whether our *search procedure* can manufacture attractive candidates when no genuine predictive relationship exists.

**Implementation requirements:**
- Define one or more null-generating procedures that preserve relevant dependence/volatility structure while breaking the hypothesized predictive alignment.
- Use block shifts or other dependence-preserving randomization rather than naive IID shuffling when IID assumptions are not justified.
- Run the same discovery, ranking, parameter selection, and multiple-testing pipeline on real and null data.
- Record how often the pipeline finds candidates that pass nominal thresholds under the null.
- Include simple negative controls such as label shuffling only where the shuffling scheme preserves the dependence assumptions needed by that test.

**Caution:** No single synthetic null captures every market property. Document what each control preserves and destroys; use multiple controls where appropriate.

## 5. Bootstrap the time series/path, not only the final trade list

**Source-derived point:** The report warns that resampling a completed trade list can destroy volatility clustering and path dependence and can understate drawdown. It recommends block/stationary bootstrap on the time series or bar returns, followed by re-running the strategy on each reconstructed path.

**Project interpretation:** Confidence intervals for expectancy and especially drawdown should reflect the market path and the strategy's state/position rules, not just shuffled independent trades.

**Implementation requirements:**
- Use a dependence-aware block or stationary bootstrap on an appropriate time-series representation.
- Re-run signal generation, entries, exits, and portfolio constraints on each reconstructed path where feasible.
- Select block length using a documented method and provide sensitivity analysis.
- Preserve relevant session/event structure or explicitly state when the bootstrap destroys it.
- Treat trade-list Monte Carlo only as a secondary diagnostic, not as the primary path-dependent confidence interval.

## 6. Treat OTC spot XAUUSD volume/order-flow as feed-specific, not consolidated institutional flow

**Source-derived point:** The report emphasizes that spot XAUUSD is OTC and fragmented; there is no single consolidated spot tape/order book. Broker tick volume is not automatically traded volume or global institutional flow. Futures order-book data is a different venue/instrument.

**Project interpretation:** Do not label tick-volume increases as smart-money entry, absorption, or institutional buying without source data that can actually establish those claims.

**Implementation requirements:**
- Document exactly what the selected provider's tick-volume field measures.
- Name such variables as feed-specific activity/quote-update proxies unless verified otherwise.
- Keep futures trades/quotes/depth in a separate venue-specific research track; explicitly model contract, roll, session, and basis before testing transfer to spot.
- Test whether volume proxies add incremental value beyond OHLC, and report provider/feed dependence.
- Do not use volume as an independent confirmation if it is merely another transformation of the same price/activity process.

## 7. Protect Validation and Lockbox from repeated adaptive use

**Source-derived point:** The report warns that repeatedly viewing Validation and adjusting rules turns it into de facto training data. It proposes model selection within purged/embargoed development folds, a one-time validation confirmation, and a sealed one-shot Lockbox.

**Project interpretation:** The data split is not protective if the research process keeps adapting to observed validation outcomes.

**Implementation requirements:**
- Record every access to Validation/Lockbox and every decision influenced by it.
- Use purged/embargoed chronological or CPCV-style folds within Development for model/rule selection, where sample size and label structure support it.
- Freeze the candidate, rules, costs, thresholds, and analysis plan before opening Validation.
- Treat Validation as a single pre-specified confirmation; any subsequent tuning requires a new untouched sample or an explicit downgrade of its status.
- Keep Lockbox sealed until the pipeline and decision rule are frozen; open once for the registered final test.
- Preserve the exact data snapshot, code commit, and report for the one-shot run.

## Cross-cutting decisions to carry into the final synthesis

1. **The research engine itself needs validation.** Negative controls must test whether the search pipeline manufactures edges from null data.
2. **The event is the statistical unit.** Raw bar/trade counts must not be mistaken for independent evidence.
3. **Discovery and execution are distinct.** Shape similarity is hypothesis generation; path-aware executable tests determine tradability.
4. **Latency is part of the hypothesis.** A signal must survive realistic post-confirmation entry and delay stress.
5. **Uncertainty must preserve path structure.** Trade-list resampling alone is insufficient for path-dependent drawdown claims.
6. **Data semantics constrain claims.** Spot tick volume cannot be promoted to consolidated institutional order flow.
7. **Validation governance is a process, not merely date ranges.** Repeated adaptive use invalidates the intended out-of-sample status.

## Items to reconcile during the final methodology synthesis

- Choose event de-duplication and uniqueness-weighting rules without optimizing them on outcomes.
- Specify the null-generating mechanisms and what temporal properties each preserves.
- Decide how session/event clustering is handled in block bootstrap.
- Confirm the exact execution-delay convention for each signal timeframe.
- Keep spot XAUUSD and futures microstructure analyses separate unless a basis/transfer model is specified.
- Revisit the precise Dev/Validation/Lockbox date boundaries in the full research plan before any formal backtest; this addendum does not authorize changing or opening any existing sealed sample.

## Work log

- 2026-12-15: Extracted and documented seven methodological findings from the supplied independent research-design report. No data download, strategy backtest, parameter search, or Lockbox access was performed.
