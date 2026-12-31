# Independent reviewer 3 — full protocol review intake and technical audit

**Received:** 2026-12-15  
**Source supplied in this conversation:** attached text artifact `Pasted text(9).txt` (713 lines, 5,786 whitespace-delimited words, 55,540 bytes). The message also describes a separate report named `XAUUSD_setup_discovery_protocol.md` (589 lines) and a companion `quant_setup_tests.py`; those two named artifacts were not present among the mounted files available for inspection in this turn. Therefore this intake assesses the 713-line attached report only; the claimed companion implementation and the separate 589-line report have not been independently inspected or run.
**Status:** INTAKED; implementation deferred pending the user's remaining reviewer opinions.

## 1. Main architecture proposed by this reviewer

The report proposes a six-layer process:
- L0 data contract and immutable raw-data policy;
- L1 operational preregistration and a finite candidate budget;
- L2 parallel motif discovery on normalized Close and OHLC/microstructure features;
- L3 deterministic event-schema operationalization;
- L4 hierarchical evaluation with WFA, CPCV, CSCV/PBO, multiple-testing controls and one-shot Validation/Lockbox;
- L5 post-acceptance monitoring and suspension/refit rules.

The proposed candidate budget is at most 50 hypothesis families and 300 executable candidates. These are explicitly proposals, not accepted project constants.

## 2. Important contributions to retain for consolidated design

1. **Operational preregistration:** define success, labels/horizon, execution costs, candidate families and cap, selection rule, tests, stopping rule, Lockbox policy, and acceptance gates before examining validation outcomes.
2. **Two discovery tracks:** shape-first motif discovery on locally normalized Close, and a separate behavior/path-aware track using OHLC and microstructure features.
3. **Null controls and predictive value:** separate motif recurrence from forward predictability; use null generators and information/predictive comparisons rather than treating recurrence as edge.
4. **Causal availability timestamps:** features must carry availability time; a feature completed at the close of bar t cannot be traded before the next executable quote.
5. **Episode-level statistics:** cluster overlapping signals into unique market episodes; perform primary dependence-aware inference at episode level, with trade-level and portfolio-level reporting as distinct estimands.
6. **Portfolio realism:** account for simultaneous signals, exposure and one-trade-per-event rather than assuming every signal is an independent trade.
7. **Regime ex ante:** regimes must be constructed only from lagged/available features, not future peaks/troughs.
8. **Lockbox governance:** freeze code, parameters, candidate list, data version and hashes before one-shot access; any tuning after inspection invalidates the untouched-OOS claim.
9. **Monitoring:** predefine suspension triggers when net expectancy confidence intervals include zero or realized costs exceed the frozen model.
10. **Fair baselines:** match risk, trade count, timing/horizon and relevant market-state distributions; include random-entry, simple momentum/breakout, trend and mean-reversion controls.

## 3. Material technical issues found in the attached reference code/text

### 3.1 G4 single-trade simulator
The report reproduces the earlier G4 sketch, which is already known to contain wrong-side Bid/Ask checks, an optimistic-mode stop-only bug, gap-through-stop optimism, and ambiguous available_bar semantics. It must not replace the saved G4 v2 baseline. No new G4 code changes are made from this review.

### 3.2 G5 purged_kfold_splits
The function is a basic purged K-fold helper, not CPCV and not chronological walk-forward. It splits by row index, does not enforce chronological train-before-test, assumes valid ordered label intervals, and applies only a post-test embargo. It lacks input validation and explicit support for disjoint test intervals. Keep separate implementations and names for chronological WFA, purged K-fold and CPCV.

### 3.3 G5 stationary_bootstrap_ci
The code is a scalar-series mean-CI helper, not a market-path bootstrap. It does not regenerate OHLC, signals, fills, stops/targets or portfolio constraints. It assumes circular wrap-around and needs validation for empty/non-finite data, positive block length and bootstrap count. Block-length sensitivity and the stationarity/local-stationarity assumption must be reported. Do not call this a full strategy/path bootstrap.

### 3.4 G6 PSR / DSR code — material formula defect
The displayed PSR expression and the supplied implementation are inconsistent with the standard PSR variance adjustment. In the code:
`denom = 1 - skew*sharpe + (kurt - 1)/4 * sharpe**2`
is used directly in the z-statistic. The standard expression requires the **square root** of this variance term in the denominator. As written, the z-score and PSR can be materially mis-scaled. Add numerical reference tests against the published formula before use.

The `expected_max_sharpe` helper also assumes a unit-scale, zero-mean trial-Sharpe distribution. A practical expected-maximum calculation must incorporate the estimated mean and dispersion of the trial Sharpe distribution (and defensible effective-trial assumptions); the helper's output should not be treated as a calibrated SR benchmark for heterogeneous/correlated candidates. The report itself acknowledges N_eff uncertainty, but the code does not solve it.

The code's DSR output is therefore **not approved as an acceptance gate**. No DSR result has been calculated for project strategies.

### 3.5 PBO definition
The report describes PBO using `Pr(omega <= 0)` but then gives `omega = Perf_OOS / Perf_IS`, while noting definitions vary. This is not a sufficiently specified canonical CSCV/PBO implementation. Standard PBO uses the rank of the selected in-sample winner in the OOS candidate distribution and a logit transform of that relative rank. The exact rank convention, tie handling, split construction and sign must be specified. A raw OOS/IS performance ratio is not interchangeable with canonical PBO.

### 3.6 WFE
The proposed raw mean-return ratio is unstable when IS mean is near zero or negative. WFE must remain a descriptive diagnostic, accompanied by absolute IS/OOS performance and an explicit zero/negative-denominator policy; it must not be a standalone acceptance gate.

### 3.7 Embargo
The report correctly notes that a simple fraction-of-test formula is not enough for this project. Embargo units, label horizon, information availability, serial dependence and chronological constraints must be explicitly specified. ACF alone does not determine a universally valid embargo.

### 3.8 Multiple testing and predictive tests
White Reality Check, SPA, Romano–Wolf step-down, DM and Clark–West have distinct nulls and assumptions. The final protocol must select a primary endpoint and hierarchy before results are viewed. Clark–West is not a generic test for arbitrary feature ablation; it applies under nested forecast-model conditions. DM requires a valid loss differential and dependence-aware variance.

### 3.9 Motif null models
IID/white-noise or phase-randomized nulls test different properties. No single null preserves all relevant structure (volatility clustering, session/time-of-day patterns, autocorrelation, regime structure and feature/label dependence). The null suite must be tied to explicit hypotheses, with preservation diagnostics and the complete discovery-selection pipeline rerun under each null where appropriate.

### 3.10 Source and implementation verification limits
The report lists 28 references and states that references were verified, but no external source verification was performed in this intake. The separately named `quant_setup_tests.py` was not present in the mounted artifact and has not been inspected or executed. Therefore no claim is made that the companion implementation is correct or tested.

## 4. Preliminary disposition

| Proposal | Preliminary disposition |
|---|---|
| Six-layer L0–L5 architecture | RETAIN as a useful organizing framework |
| 50-family / 300-candidate cap | CANDIDATE BUDGET only; reconcile with earlier proposals and power/search-space analysis |
| Parallel Close and OHLC discovery | RETAIN as separate tracks |
| Null recurrence + predictive-value filters | RETAIN, with multiple null generators and explicit estimands |
| Episode-level primary inference | RETAIN; define episode identity independently of pattern family |
| Portfolio-level overlap/exposure | REQUIRED before strategy-level conclusions |
| WFA + CPCV + CSCV/PBO | RETAIN as distinct tools; no substitution for sealed chronological Lockbox |
| Romano–Wolf step-down as primary multiple-test procedure | CANDIDATE; compare with SPA/White RC and define family hierarchy |
| PSR/DSR code as supplied | REJECT pending formula correction and benchmark tests |
| PBO ratio definition as supplied | REJECT as underspecified/noncanonical |
| WFE as acceptance gate | REJECT as standalone gate; descriptive only |
| G4/G5 snippets | DO NOT ADOPT unchanged |
| L5 suspension monitoring | RETAIN as post-acceptance policy candidate |

## 5. Relationship to the earlier reviewer opinions

This review reinforces the earlier concerns about:
- finite candidate accounting and preregistration;
- distinct WFA, CPCV, CSCV/PBO and Lockbox roles;
- Bid/Ask-aware execution, delayed entry and gap handling;
- episode-level deduplication and portfolio sequencing;
- dependence-aware inference and limits of scalar bootstrap helpers;
- feed-specific OTC volume/spread semantics.

It adds a concrete PSR denominator defect in the supplied G6 code, a stronger distinction between episode/trade/portfolio estimands, an L5 monitoring/suspension layer, and a detailed six-layer architecture.

## 6. Open decisions for the consolidated protocol

1. Exact candidate budget (50/300 vs other proposals), family hierarchy and immutable trial ledger.
2. Exact Close normalization, motif search lengths, exclusion zones, and OHLC feature representation.
3. Null generators and preservation diagnostics for each explicit null hypothesis.
4. Primary endpoint, episode definition, and portfolio aggregation.
5. Primary family-wise multiple-testing procedure (SPA/White RC vs Romano–Wolf or a justified hierarchy).
6. Corrected PSR/DSR reference implementation and defensible effective-trial estimation.
7. Canonical CSCV/PBO rank/logit definition and sensitivity to partitions.
8. WFA chronology, CPCV construction, label purging and embargo units.
9. Stationary bootstrap target object (episode returns vs market paths) and block-length selection.
10. Versioned reconciliation of data splits, acceptance thresholds, power requirements and cost stress.
11. Broker/feed execution calibration and post-acceptance monitoring triggers.

## 7. Scope and non-claims

- This is review intake and code/text inspection, not implementation.
- No XAUUSD candles were read, downloaded, or modified.
- No historical backtest or profitability test was run.
- No Validation or Lockbox data was accessed.
- The companion `quant_setup_tests.py` and the separately described 589-line report were not available for direct inspection.
- G4 v2 remains unchanged and provisional.
- Further reviewer opinions are still expected; consolidate all opinions before changing the simulator or adopting final statistical thresholds.
