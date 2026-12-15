# Independent audit of the supplied XAUUSD discovery protocol

**Date:** 2026-12-15  
**Source:** User-supplied pasted report, 714 lines.  
**Scope:** Methodological and code-level review only. No market-data audit, execution on project data, or strategy performance test.  
**Status:** REVIEWED; important design contributions retained, reference code not approved for production.

## 1. Overall assessment

The report is substantially more operational than a catalogue of trading methods. Its strongest contributions are: separating discovery from executable rule definition; explicit event/availability timestamps; a candidate budget; dependence-aware inference; episode-level deduplication; negative controls against the discovery process itself; execution-delay stress; and one-shot Validation/Lockbox governance.

It should be adopted as a design input, not copied as an immutable final specification. Several equations, thresholds, implementation details, and market-data assumptions need correction or project-specific decisions before preregistration. No setup is proven profitable by this report.

## 2. Critical code defects in the supplied reference implementation

### 2.1 G4 simulate_trade: incorrect Bid/Ask trigger sides

For a long position, exits are evaluated on Bid. The main-loop stop/target checks use Bid correctly, but the entry-bar immediate-stop check uses ask_low; it should be based on the executable exit side (Bid), with explicit treatment of a gap at entry.

For a short position, exits are evaluated on Ask. The main loop currently checks bid_high for stop and bid_low for target. Both are wrong-side checks; they must use Ask high/low respectively.

These differences can change whether a trade is stopped, targeted, or left open.

### 2.2 G4 conservative_intrabar=False can ignore a stop

The condition only handles a stop when the conservative flag is true or both barriers were hit. If conservative_intrabar=False and only the stop is hit, the code falls through and ignores the stop entirely. A non-conservative mode must still execute a stop when it alone is touched; the flag should only resolve the both-touched case.

### 2.3 Entry-bar and gap-through semantics are underspecified

The implementation fills a stop at the stop price even if the market opens or gaps beyond it. This can be optimistic. The simulator must define:
- whether a stop-market order fills at the stop or at the first available executable quote after a gap;
- whether a trade is rejected, immediately closed, or filled at the worse quote when the entry bar opens beyond its invalidation/stop level;
- how slippage is applied to market entry, stop-market exit, target limit exit, and time exit separately.

A single fixed slippage adjustment is not an adequate universal fill model.

### 2.4 available_bar has a semantic off-by-one ambiguity

The dataclass comment says available_bar is the first bar in which entry may occur, but the function sets start = available_bar + 1. The prose also describes entry on the next bar after confirmation. The field should be renamed to confirmation_bar if the intended convention is next-bar entry, or the index arithmetic should be changed. One unambiguous convention must be tested at exact bar boundaries.

### 2.5 Unused and incomplete fields

Signal.entry_ref is unused. The function does not implement a separate invalidation rule, position sizing, partial fills, order expiry before entry, or a full portfolio state. The reference code is a single-trade sketch, not a production backtester.

### 2.6 Required unit tests before any use

At minimum, hand-computed tests must cover long and short trades, correct Bid/Ask side, stop-only touch, target-only touch, both barriers touched, neither touched, gap through stop, gap at entry, expiry, no valid entry bar, delayed entry, and slippage by execution type. Include adversarial cases where Bid and Ask OHLC differ enough that the wrong-side implementation produces a different result.

**Decision:** G4 must not be used for research results until rewritten and independently tested.

## 3. Critical limitations in G5 statistical helper code

### 3.1 Purged K-fold is not CPCV and is not automatically chronological

The supplied purged_kfold_splits creates contiguous folds over sample index and removes overlapping label intervals. It is a basic purged K-fold helper, not a CPCV implementation. It does not enforce train-before-test chronology, and the embargo is applied only after the test interval. That may be acceptable for a particular symmetric CV design, but it is not a substitute for chronological walk-forward evaluation. The code also assumes rows are correctly ordered and label intervals are valid.

Required additions: explicit timestamp ordering checks, label-interval validation, clear embargo units, tests for multiple/disjoint test intervals, and separate implementations/names for purged K-fold, CPCV, and chronological walk-forward.

### 3.2 Stationary bootstrap helper is only a mean-CI utility

The function resamples the supplied scalar series and returns a confidence interval for its mean. It does not reconstruct OHLC paths, rerun signal generation, fills, stops/targets, or portfolio constraints. Therefore it does not implement the report's stronger recommendation to bootstrap market paths and rerun the strategy. Treat it as a narrow dependent-mean helper only.

Add input validation for block_len, empty arrays, and finite values; document the circular wrap assumption; and separately implement a path/bootstrap pipeline if required.

### 3.3 DSR helper omits key calibration inputs

The expected_max_sharpe approximation assumes a simplified null with independent normal trials and effectively fixes the scale of the Sharpe distribution. A practical DSR implementation needs the estimated dispersion and mean of the trial Sharpe distribution (and a defensible effective-trial estimate), not just raw trial count inserted into a unit-scale approximation. Correlated candidates and heterogeneous families make this especially important.

The n_obs must be defined as the number of return observations under a consistent sampling convention; it must not be silently replaced by the number of trades. Sharpe must be non-annualized consistently with the formula. Small samples make skew/kurtosis estimates unstable.

**Decision:** Do not use the supplied DSR function as an acceptance gate without replacing it with a validated implementation and tests against reference calculations.

## 4. Design points to retain, with qualifications

1. **Pre-registration at family/protocol level:** retain discovery freedom but record family definitions, candidate budget, selection rule, costs, metrics, and stopping rules before examining validation outcomes.
2. **Candidate budget:** 50 families / 300 executable candidates are proposals, not universal statistical constants. They do not by themselves determine N_eff; estimate dependence and record every attempted variant, including failed ones.
3. **Two discovery tracks:** keep shape-first Close/return motifs and path-aware OHLC motifs separate, then compare them under common chronological splits and execution rules.
4. **Null controls:** run the complete discovery-and-selection pipeline on dependence-aware null/synthetic controls. Use multiple null constructions and state what each preserves; do not rely on naive IID shuffling for dependent series.
5. **Episode-level statistics:** define event identity independently of pattern family. The suggested key includes pattern_family and can still count one underlying sweep/displacement/BOS episode multiple times because the family differs. Use a parent episode_id plus separate child signal/pattern labels.
6. **Delayed execution:** test earliest executable post-confirmation quote plus predeclared t+1/t+2 delays, recalculating all fills and risk distances.
7. **Validation governance:** freeze code, data snapshot, candidate list, and decision rule before one-shot Validation and Lockbox access. Any tuning after viewing them changes their status.
8. **Spot OTC volume semantics:** keep broker tick activity separate from consolidated traded volume or institutional order flow. Futures order-book data is a separate venue/instrument track.
9. **Baselines and ablation:** compare against simple trend, momentum, breakout, mean-reversion, and matched random-entry baselines; test the incremental value of each feature.

## 5. Project-specific issues that must be resolved

### 5.1 Data feed versus execution broker

The project archive has historically included separate Dukascopy Bid/Ask candles, while the user's execution environment is LiteFinance MT5 XAUUSD. These must not be conflated. Signal discovery may use a documented research feed, but execution costs and fills must be calibrated to the actual broker/account/feed. A reported zero spread does not imply zero total trading cost; commission, slippage, swaps, quote behavior, and account-specific execution conditions must be verified. Do not substitute Dukascopy spread statistics for LiteFinance execution costs.

### 5.2 Existing date split and acceptance criteria are not silently replaced

The project already has a provisional Dev/Validation/Lockbox plan and previously recorded acceptance thresholds. The supplied report proposes some different thresholds (for example, 200 independent OOS trades or power analysis, PBO bands, and other gates). These are alternatives to reconcile in a formal preregistration—not permission to overwrite earlier decisions or open a sealed sample.

Before any outcome analysis, create a decision table that identifies each conflict, the proposed resolution, and the reason. Keep the prior plan versioned.

### 5.3 Candidate count and motif search budget

Matrix Profile across multiple lengths/resolutions, shapelets, DTW variants, feature sets, and thresholds can create a very large hidden candidate space. Define the exact search grid, number of attempted configurations, exclusion-zone policy, motif-to-rule conversion budget, and how duplicate motifs are grouped. An unsupervised motif's frequency or null rarity does not establish forward predictability or tradability.

### 5.4 Statistical tests have distinct roles

Do not treat DSR, PBO, WFE, CPCV, Step-down, DM, Clark-West, and bootstrap as interchangeable votes. Each has assumptions and a specific estimand. Use a hierarchical analysis plan that states:
- primary economic endpoint (net expectancy per unique episode / portfolio return, with a dependence-aware CI);
- primary family-wise selection test and benchmark;
- secondary diagnostics (DSR, PBO, WFE, Sharpe, PF);
- chronological confirmation design;
- null controls and sensitivity analyses.

CPCV/CSCV are not replacements for a sealed chronological Lockbox. PBO is a diagnostic estimate, not proof of no overfit. WFE is unstable when its denominator is near zero. Clark-West applies only under its model-comparison conditions; it is not a generic test for adding any feature to a trading rule.

### 5.5 Some proposed gates are internally inconsistent or underspecified

- The summary in J2 contains a malformed PBO0.5 expression; do not infer its intended threshold from the typo. The table elsewhere proposes <0.20 for acceptance.
- A claim of positive results in at least 70% of OOS years needs a defined minimum number of years and a rule for a short OOS sample.
- Positive results in days at p95 spread needs a precise definition of spread measurement and aggregation; execution-level spread/slippage stress is more direct.
- The proposed minimum 200 independent OOS trades is not automatically sufficient. Power and CI width depend on variance, dependence, effect size, and the number of independent episodes.

## 6. Corrections and decisions before implementation

Priority order:

1. Rewrite and unit-test the execution simulator (Bid/Ask sides, gaps, both-hit logic, timing, costs).
2. Define data contract and distinguish research feed from broker execution feed.
3. Freeze the event/episode identity and deduplication rules.
4. Reconcile all prior date splits and acceptance thresholds in a versioned preregistration.
5. Define the exact candidate budget and full search accounting for motif discovery.
6. Implement separate, tested modules for chronological WFA, purged CV/CPCV, null controls, and dependence-aware inference.
7. Replace/validate the DSR helper and specify exactly what is bootstrapped.
8. Only after these steps, run discovery on eligible audited data; do not open Validation/Lockbox during development.

## 7. Conclusion

**Adopt:** the layered discovery architecture, two parallel motif tracks, null controls, event-level counting, realistic delayed execution, and strict validation governance.

**Do not adopt unchanged:** G4 simulator, G5 purged-split helper, G5 stationary-bootstrap helper as a path bootstrap, or G6 DSR helper.

**Not yet decided:** exact candidate budget, primary multiple-testing procedure, final OOS trade/power threshold, spread/slippage model, regime definitions, and whether the existing date split needs a versioned revision.

No data were downloaded or modified. No strategy was backtested. No Validation or Lockbox data were opened. No profitability claim is made.
