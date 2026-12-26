# Independent reviewer 4 — PRISM XAUUSD methodology report audit

**Received:** 2026-12-15  
**Source:** newly attached `Pasted text(10).txt`, 501 lines, 6,584 whitespace-delimited words, 63,504 bytes. The attachment is the full PRISM methodology report (sections 0–J and appendices), not the companion `quant_setup_tests.py`. The latter was not attached and has not been executed.
**Status:** REVIEW INTAKE; no simulator changes and no historical backtest.

## 1. Core proposal

The report proposes PRISM: data/cost foundation → parallel candidate discovery (motifs/shapelets, candle structure, theoretical families) → ten-field mechanical rule definition → Triple Barrier/event sampling and overlap handling → economic/statistical filters → walk-forward, Validation and one-shot Lockbox → combination, ablation and regime robustness.

It also proposes DSR, PBO/CSCV, WFE, Reality Check/SPA, stationary bootstrap, cost stress, and power analysis. No specific setup is claimed profitable.

## 2. Contributions to retain

- Separate pattern recurrence from tradable predictive edge.
- Parallel, separately logged discovery families: data-driven motifs, OHLC/candle structure, and explicit theory-derived hypotheses.
- Ten-field event specification with formation, completion, usable confirmation, executable entry, entry side, invalidation, stop, target, expiry and cancellation.
- Causal feature availability and next-executable-quote entry.
- Bid/Ask-aware execution, slippage and swap modeling; stress costs and news regimes.
- Distinguish overlapping labels, correlated strategy returns and concurrent trades.
- Register every attempt, including failed variants, for multiple-testing control.
- Require matched baselines, ablation and year/regime breakdowns.
- Treat underpowered results as inconclusive rather than automatically negative.
- Treat tick volume as activity proxy, not proof of institutional flow.
- Preserve a sealed Lockbox and do not tune thresholds after seeing it.

## 3. Material corrections and conflicts

### 3.1 Lockbox completeness claim is false for the currently known archive
The report says the 2025-01 through 2026-11 Lockbox is complete as of 2026-12-15. That is not supported by the project's latest known archive QA: July 2026 ends early (20:59 UTC) and October 2026 ends on October 30 at 20:59 UTC; both were recorded as known incomplete monthly windows. The archive's latest previously audited endpoint was 2026-12-04, not proof that every Lockbox bar exists. Therefore **do not declare the Lockbox complete or access it** until a fresh coverage audit resolves the known gaps and confirms all required Bid/Ask bars. No Lockbox data was accessed in this review.

### 3.2 Cost formula can double-count spread
The report says entry/exit use executable quotes (Long: Ask in, Bid out; Short: Bid in, Ask out), but its round-trip cost formula separately adds Spread, and its pseudocode subtracts that total from the quote-side entry/exit PnL. If actual Bid/Ask fills are used, spread is already embedded in the price difference. Subtracting Spread again double-counts it. Choose exactly one consistent accounting convention:
- executable Bid/Ask fills, then add only costs not embedded in those quotes (slippage, commission, swap, etc.); or
- mid-price fills, then explicitly deduct spread once plus other costs.
The same convention must be used for stop/target triggers and fills.

### 3.3 Session/DST wording is internally inconsistent
“GMT fixed session boundaries” plus DST conversion is ambiguous. London and New York killzones are defined in local market time; their UTC offsets change seasonally. Store timestamps in UTC, define sessions in the relevant IANA timezone, and convert each date using its DST rules. A single fixed UTC window will drift relative to local sessions during part of the year.

### 3.4 DSR/PSR and effective-trial calibration
The displayed PSR expression includes a square-root variance adjustment, but the companion source code is absent; the implementation cannot be certified from the report. DSR additionally depends on a correctly calibrated expected-maximum Sharpe and the actual/effective trial distribution. The report's claim that setting V=1/(T−1) is a “minimum” and that it yields a valid upper bound needs a formal derivation and reference tests; do not silently treat it as a measured V. DSR >0.95 is not a posterior probability that a strategy is profitable; it is a probability-style statistic relative to a benchmark Sharpe under its assumptions.

### 3.5 MinBTL numerical claims need reconciliation
The report gives an approximation involving (2\ln(N)/SR^2), then claims five years supports about 45 independent configurations and two years about seven. Those numerical examples do not follow from the displayed inequality for annual Sharpe equal to one (which gives about 7.6 and 3.9 years respectively). The exact MinBTL equation, assumptions, SR scale, N_eff and numerical examples must be reconciled against the cited paper and reference implementation before use as a gate.

### 3.6 Power calculations are iid planning approximations
The 785 and 3,140 trade examples follow the displayed normal-mean approximation for sigma=1R, delta=0.1R/0.05R, alpha=.05 and 80% power. But trades/episodes are not generally independent, and multiple testing, skew/heavy tails, heteroskedasticity and selection increase required sample size. Use this only as a first-pass planning calculation; estimate effective sample size and power using the preregistered primary estimand and dependence-aware simulation/bootstrap.

### 3.7 Acceptance gates conflict with the project's earlier provisional gates
This report proposes PBO <0.5 (desirable <0.3), 150–300 OOS trades, PF ≥1.3, and one positive OOS year. The existing project design previously proposed PBO ≤0.25, OOS trades ≥300, expectancy >0.05R with CI above zero, and additional DSR/WFE/cost-stress requirements. These values must be compared in a versioned decision table, not overwritten. PBO <0.5 alone is weak as a gate; WFE can be unstable when IS performance is near zero/negative; “one positive OOS year” is insufficient as a stand-alone robustness criterion.

### 3.8 Validation/Lockbox governance needs candidate-family control
A one-time Validation decision per candidate can still produce selection bias when many candidates are advanced. Define the number of candidates entering Validation, the selection rule across the whole family, and how multiplicity is controlled. Lockbox access must be once for the frozen final candidate set and frozen code/data/cost model, not repeated per revised candidate.

### 3.9 Triple Barrier, CUSUM and purged CV have distinct jobs
CUSUM event sampling does not itself remove overlapping label intervals. Triple Barrier defines event outcomes, purging removes train observations whose information intervals overlap test intervals, embargo handles post-test leakage/dependence, and a trade simulator determines executable fills. These components must remain distinct. The supplied report's Purged K-Fold label is not evidence that the companion implementation is correct or that it implements CPCV/WFA.

### 3.10 Cost assumptions must be feed/account specific
Generic quoted XAUUSD spread ranges, rollover windows, trading hours and fixed slippage amounts are not universal. The project must distinguish Dukascopy research Bid/Ask from LiteFinance execution conditions, and verify broker/account-specific commission, swap, spread and session schedule. A zero-spread account setting does not imply zero execution cost or make a separate historical feed's spread representative.

### 3.11 Other claims requiring source/implementation verification
The claims that particular recent Elliott studies show no edge, the asserted XAUUSD structural breaks, market hours and typical spread ranges, and the 28-reference bibliography have not been independently source-checked in this intake. The report's source links should be checked individually before treating these as established facts. No companion code was available to run.

## 4. Preliminary disposition

| Proposal | Disposition |
|---|---|
| PRISM six-stage research workflow | RETAIN as candidate architecture |
| Parallel motif / OHLC / theory tracks | RETAIN, with strict trial accounting |
| Ten-field mechanical rule schema | RETAIN and align with existing event-timestamp schema |
| Triple Barrier + event sampling | RETAIN as separate components; specify label and episode semantics |
| DSR / PBO / WFE / SPA / bootstrap | RETAIN as candidate diagnostics; no metric accepted until reference implementation and estimand are validated |
| Bid/Ask execution | RETAIN; correct the double-counting ambiguity before coding |
| UTC storage + DST-aware local sessions | RETAIN; reject fixed-UTC killzone windows |
| Lockbox 2025-01..2026-11 declared complete | REJECT pending fresh archive coverage QA |
| 150–300 OOS trades as sufficient | UNDECIDED; reconcile with power/effective sample size |
| PBO <0.5 and WFE ≥0.5 as gates | UNDECIDED; reconcile with prior project criteria |
| MinBTL numeric examples | REJECT pending formula/example reconciliation |
| Companion `quant_setup_tests.py` | NOT VERIFIED; file not attached, not inspected or executed |

## 5. Relation to previous reviews

This report reinforces the earlier opinions on preregistration, finite trial accounting, separate discovery and validation, causal timestamps, executable Bid/Ask prices, path-dependent labeling, multiple-testing correction, matched baselines and sealed Lockbox governance.

It adds a concrete PRISM architecture, detailed cost/execution section, a ten-field setup schema, a proposed power calculation, and proposed numerical acceptance gates. It also contains conflicts with known project facts and prior thresholds, particularly the claim that the Lockbox data are complete and the cost formula's possible spread double count.

## 6. Required follow-up before implementation

1. Inspect and run the actual `quant_setup_tests.py` once the source file is available; compare every statistical function with published formulas and independent numerical fixtures.
2. Reconcile MinBTL equation and examples.
3. Correct the spread accounting convention and write tests that prove spread is charged exactly once.
4. Perform a fresh Bid/Ask coverage audit for the entire proposed Lockbox window, including known July/October 2026 gaps, without modifying raw data.
5. Freeze session definitions in IANA zones and test DST transition weeks.
6. Reconcile all candidate budgets and thresholds from previous reviewers in a decision log.
7. Define episode-level and portfolio-level estimands, effective sample size, and dependence-aware power.
8. Specify Validation candidate-family gate and one-shot Lockbox access protocol.

## 7. Scope and non-claims

- This intake is based on the 501-line PRISM report attachment.
- The companion `quant_setup_tests.py` was not attached and has not been executed.
- External references have not been independently re-verified in this intake.
- No XAUUSD data was read, downloaded, or modified.
- No backtest, Validation test or Lockbox test was run.
- No G4 simulator changes were made.
- No setup is declared profitable.
