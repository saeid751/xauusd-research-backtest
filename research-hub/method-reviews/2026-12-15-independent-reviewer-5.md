# Independent Reviewer 5 — XAUUSD setup-discovery research design

**Received:** 2026-12-15  
**Source:** Full Persian submission pasted directly by the user in the conversation, titled “طرح مستقل پژوهش برای کشف ستاپ‌های XAUUSD”.  
**Scope stated by reviewer:** Methodology and research design only. No project data, simulator code, or trade results were inspected. No setup is claimed profitable.

## 1. Core proposal

The reviewer recommends a staged pipeline:

**Causal pattern discovery → event study → mechanical trading-rule specification → chronological walk-forward validation → one sealed Lockbox evaluation.**

The key distinction is between a recurring shape and an executable strategy with positive net expectancy. Motif frequency is not evidence of tradable edge.

## 2. Critique of the prior Infinall design

The reviewer considers preregistration, chronological Development/Validation/Lockbox, multiple-testing controls, fair baselines, mechanical definitions, ex-ante regimes, leakage control, dependence-aware inference, block bootstrap, carefully designed permutation tests, DSR/PBO/WFE useful but individually insufficient.

Important qualifications:
- Preregistration must cover hypothesis, features, horizon, entry/exit, costs, primary metric, and tests—not merely name a setup.
- Record the entire search universe, including parameter variants, filters, timeframes, and discarded hypotheses.
- Baselines must be comparable on holding period, direction, frequency, risk, and cost.
- Regime features and boundaries must be causal and learned from past data only.
- Feature availability needs explicit timestamps; chronological splitting alone does not prevent leakage.
- Bootstrap blocks should preserve temporal dependence; block length and sensitivity must be predeclared or independently justified.
- Permutation requires a clearly stated null and preservation of relevant temporal/conditioning structure; random row shuffling is generally inappropriate.
- DSR, PBO, and WFE are complementary diagnostics, not proof of edge.

## 3. Data split and Lockbox governance

The proposed project split—Development 2016–2022, Validation 2023–2024, Lockbox 2025–November 2026—is accepted only as a provisional chronological design. Statistical sufficiency cannot be inferred from calendar dates alone; assess independent trades/events, holding periods, label overlap, and market conditions.

Before splitting, audit feed changes, quality, timezone, and execution semantics without using Lockbox outcomes to choose strategies. If Lockbox coverage is incomplete, do not synthesize missing future data or claim it was tested. Hash/version code, data, settings, and metrics before the one-time final evaluation. Any tuning after observing Lockbox consumes it; a fresh future holdout is then required.

## 4. Discovery and modeling recommendations

### 4.1 Close-first discovery, then OHLC/Bid-Ask validation

Use normalized Close windows and OHLC features to discover motifs or recurring states without trade labels. Close/Line is a lower-complexity exploratory representation, not a validation substitute: it omits wick/path and executable quote information. Validate candidate motifs on OHLC and Bid/Ask. If a motif completes only when a bar closes, do not assume execution at that same close without a separately justified fill model; use the next executable price as the conservative default.

### 4.2 Method-family roles

- Close/Line motifs and simple statistical counts: interpretable first-pass discovery, but normalization and missing path information can mislead.
- Clustering: exploratory grouping only; fit transformations/clusters within each training fold.
- DTW: exploratory similarity under timing variation; expensive and sensitive to warping rules.
- Shapelets: potentially interpretable subsequences, but supervised selection using future labels is highly overfit-prone.
- Boosting/trees: nonlinear interaction assessment; feature importance does not establish causality.
- Regularized linear models: lower-complexity hypothesis testing, with all fitting/regularization choices confined to training folds.
- HMM/regime models: use causal filtering only; bidirectional smoothing leaks future information.
- ICT/SMC, PA, Elliott, Fibonacci: separate hypothesis families, operationalized into deterministic rules.
- Trend/momentum, mean-reversion, breakout: simpler predeclared families useful for baselines and comparisons; no presumed superiority.

After the independent discovery protocol is frozen, test recognized families separately under a fixed search budget. The suggested execution order prioritizes clear, mechanically definable rules before interpretively flexible families; this is a governance choice, not a claim about profitability.

## 5. Proposed end-to-end sequence

1. Verify schema, timezone, timestamp meaning, Bid/Ask quality, timeframe boundaries, and modelable costs.
2. Preregister question, features, horizon, label, exit, primary metric, tests, and total family/search budget.
3. Freeze chronological splits and purge/embargo according to label/trade horizon.
4. Define fair baselines: no-trade/cash, matched random direction/frequency, simple momentum, simple mean reversion, and a suitable risk/exposure benchmark.
5. Discover motifs/states in Development only; fit all transforms and clustering inside each training fold.
6. Run event studies at predeclared forward horizons; report event timing, uncertainty, and overlap.
7. Convert only interpretable/executable candidates into mechanical entry/exit rules.
8. Conduct Development Walk-Forward with limited selection and past-only fitting.
9. Use Validation for limited comparison and freeze one or very few finalists.
10. Run cost/sensitivity, news, and regime robustness.
11. Hash/version the frozen code, parameters, and criteria; open Lockbox once.
12. Report all outcomes, including negative results, costs, regimes, and execution limitations.

## 6. Statistical design

- Each feature must have `available_at`, not only a nominal bar timestamp.
- Define label information intervals; purge training samples whose label windows cross fold boundaries, and apply embargo where justified.
- Fit normalization, feature selection, clustering, parameters, and thresholds only within each training fold.
- Avoid counting one market move repeatedly: define unique events or explicitly model overlap in inference/bootstrap.
- Walk-Forward is chronological model-selection simulation, not a substitute for final holdout. Aggregate the stitched time-series returns as well as fold-level results; mean fold Sharpe is not necessarily portfolio Sharpe.
- Block bootstrap should resample time blocks, not independent trades, and report block-length sensitivity. For paired strategy comparisons, resample paired returns on common timestamps.
- Permutation must preserve the structure relevant to its null (e.g. block shifts or matched random signals with similar count/session/exposure); arbitrary row shuffling invalidates inference.
- Register all experiments. Consider FDR or family-wise correction; account for dependence among tests.
- DSR requires a defensible effective-trial count and return-distribution inputs; it is not a replacement for OOS.
- PBO/CSCV measures selection risk under combinatorial partitions, not a forward chronological simulation.
- WFE must be defined before testing and is unstable/uninterpretable when IS performance is near zero or negative.
- Define regimes with causal variables (past realized volatility, past trend, session); fit boundaries on training data. Small regime samples and post-hoc regime searches require multiplicity correction.
- Use simple regularized feature combinations; assess ablation by paired OOS comparison. SHAP/importance is not proof of edge.

## 7. Acceptance and rejection logic

No universal trade-count, Sharpe, or profit threshold is endorsed. Set economic thresholds before final testing. Minimum research acceptance conditions:
1. Net OOS expectancy positive after costs, with a confidence interval exceeding a predeclared minimum economic effect.
2. Performance survives base and stressed costs.
3. Not dependent on one year, a few exceptional trades, or a tiny regime.
4. Defensible improvement over fair baselines.
5. Causal executable rules and software tests supporting execution correctness.
6. Lockbox used only after the method is frozen.

Sample size should be based on return dispersion, dependence, desired CI precision, and minimum economic edge—not raw trade count alone.

Reject as executable edge if profitability exists only before costs; reject or investigate narrow parameter peaks; label inconclusive CIs as “unproven”; retire a Lockbox after retuning; and require more data where effective sample/regime counts are inadequate. Expectancy, PF, win rate, Sharpe, Sortino, drawdown, and payoff ratio each have limitations and must be interpreted with the return path, costs, CI, and effective sample size.

## 8. Mechanical trade specification and execution

For each candidate, specify:
- pattern start;
- completion;
- first usable confirmation time;
- order type, side, submission time, expiry, and non-fill rule;
- causal invalidation;
- stop/target formulas and gap/trigger rules;
- maximum lifetime;
- intrabar SL/TP conflict handling.

For conventional quote-side execution: long entry Ask and exit Bid; short entry Bid and exit Ask, provided quote semantics and order-trigger rules match the target feed/broker. Do not deduct spread twice if already embedded in Bid/Ask fills. Record commission, slippage, swap, and other costs separately. M1 cannot resolve event order inside a minute; use finer data or conservative assumptions and sensitivity reporting. Tick volume is feed-specific activity, not centralized global gold volume or proof of smart-money flow. News filters require point-in-time calendars and correct timezone/DST; adding filters after seeing losses is post-hoc selection.

## 9. External references cited by the reviewer

The submission lists Bailey et al. (PBO, 2017); Bailey & López de Prado (DSR, 2014); White (Reality Check, 2000); Hansen (SPA, 2005); López de Prado (Advances in Financial Machine Learning, 2018); Bergmeir, Hyndman & Koo (2018); Sakoe & Chiba (DTW, 1978); Keogh & Ratanamahatana (2005); Mueen et al. (motifs, 2009); Sullivan, Timmermann & White (1999); and Politis & Romano (Stationary Bootstrap, 1994). The submission supplies DOI/publisher links. These references have not been independently re-opened or source-checked as part of this intake.

## 10. Comparison notes and unresolved questions for consolidation

**Strong overlap with earlier reviewers:** causal motif discovery; Close-first then OHLC/path-aware validation; strict point-in-time availability; deterministic ten-field-like setup definitions; chronological walk-forward; one-shot sealed Lockbox; full trial accounting; cost-aware Bid/Ask simulation; no profit claim from motif recurrence; regime/ablation robustness.

**Distinct or especially explicit contributions:** baseline matching on holding period/direction/frequency/risk/cost; `available_at` on every feature; clear distinction between event-study estimand and executable trade performance; paired time-block bootstrap for strategy comparisons; matched conditional permutation nulls; warning that fold Sharpe averages differ from stitched portfolio Sharpe; no universal numeric acceptance thresholds; explicit M1 intrabar ambiguity and tick-volume semantics.

**Items to reconcile rather than adopt automatically:**
- The suggested baseline set needs exact executable definitions and exposure matching.
- “Non-overlapping events” versus overlap-aware inference is a design choice; event spacing must not be tuned on outcomes.
- The reviewer does not specify exact block-length selection, permutation construction, multiplicity procedure, or numerical economic effect.
- The proposed split dates remain conditional on fresh coverage QA; known July/October 2026 archive gaps remain unresolved in project records.
- The report does not inspect current G4/G5 source or validate any implementation. Its methodology proposals do not establish that the current simulator is correct.
- The listed papers are references supplied by the reviewer, not independently verified evidence in this intake.

## 11. Evidence and action boundary

- No XAUUSD data was read, downloaded, modified, or backtested for this review.
- No Validation or Lockbox outcomes were accessed.
- No G4 simulator or statistical helper code was inspected or changed.
- No setup or method is declared profitable.
- This is a fifth independent methodology input; consolidate only after the user confirms all reviewer opinions have arrived.
