# XAUUSD Setup Discovery Tracker

**Track:** B — strategy hypothesis research and setup discovery  
**Status:** SPECIFICATION_IN_PROGRESS / PROFITABILITY_TEST_BLOCKED  
**Canonical architecture branch:** `research/canonical-xauusd-edge-architecture-2026-12-18`  
**Decision-record branch:** `research/confirm-hssd-user-approved-2026-12-20`  
**Updated:** 2026-12-20

## Latest decision — 2026-12-20

- **User approval:** The user explicitly approved the hybrid, intelligent discovery architecture and the scope of all valid method families and testable combinations.
- **Approved architecture:** XAUUSD-HSSD — Regime-Aware Hybrid Statistical Setup Discovery.
- **Decision record:** [2026-12-20 user approval](setup-discovery-method/decisions/2026-12-20-user-approval-hssd-fa.md).
- **Canonical technical specification:** [CANONICAL_HSSD_ARCHITECTURE_FA.md](setup-discovery-method/CANONICAL_HSSD_ARCHITECTURE_FA.md).
- **Discovery tracks:** Known-Hypothesis, Shape-first, and Path-aware; independent discovery followed by common execution and statistical evaluation.
- **Important boundary:** This is approval of the research architecture, not evidence that any setup is profitable. No setup is thereby VALIDATED.
- **Execution order:** Follow the canonical specification's G0–G13 gates. Data integrity, Validation/Lockbox independence, Bid/Ask simulator correctness, and causality/leakage checks precede formal profitability backtests.
- **Status note:** The historical stage log below is retained. Its dated evidence and pending-review references are historical snapshots and must be refreshed from current repository evidence before treating them as current.

## Purpose
Discover repeatable, statistically defensible XAUUSD edges. Test each setup independently before testing pre-registered combinations. AI opinions are review inputs, never evidence of profitability.

## Current evidence
- The repository contains `research-hub/experiment-register.md` with the strategy families and required experiment fields.
- No strategy is marked `VALIDATED`.
- The main research hub says the archive is incomplete; formal profitability backtests remain blocked pending data completion and audit.
- Specification, code scaffolding, synthetic unit tests, and literature review may proceed in parallel.
- The first external review, Infinall Auto consultation #01, identified risks including multiple testing, leakage, temporal dependence, regime definition, and incomplete operational definitions.
- FreeModel consultation #02 is pending a corrected run using GPT-6.2 Astra; do not conflate this with AshnaAI DeepSeek V4.1 Flash.

## Research sequence
1. Build a catalogue of candidate setup families.
2. Write deterministic, causal rules for each setup: context, event, confirmation, entry, stop, target/exit, expiry, invalidation, and execution side.
3. Separate event time, confirmation time, and earliest tradable time.
4. Create unit tests with synthetic candles for every rule and boundary case.
5. Freeze a small set of hypotheses before inspecting performance.
6. Test each setup independently on audited data.
7. Test only pre-specified combinations after individual results are recorded.
8. Compare against fair baselines with matched holding period, risk, stop/target, session, and costs.
9. Apply walk-forward, untouched OOS, confidence intervals, dependence-aware bootstrap, multiple-testing correction, and selection-bias diagnostics.
10. Record positive, negative, null, and inconclusive results. Never delete failed experiments.
11. A candidate may be called validated only after all predeclared gates pass and forward/paper validation is complete.

## Initial catalogue
- ICT/liquidity: sweep, BSL/SSL, equal highs/lows, MSS/CHoCH/BOS, displacement, FVG/iFVG, OB, breaker, mitigation, Turtle Soup, Judas Swing, AMD/Power of Three, OTE, premium/discount, PDH/PDL, PWH/PWL, session highs/lows, killzones.
- Price action: pin bar, engulfing, inside/outside bar, false breakout, break/retest, support/resistance, trend/channel, range expansion, double top/bottom, head-and-shoulders, triangles, flags, wedges.
- Systematic baselines: trend, momentum, breakout, mean reversion, volatility expansion/contraction, session effects, simple moving-average rules.
- Context features: DXY, Treasury yields, Fed/CPI/PCE/NFP events, only with point-in-time timestamps and source provenance.
- Volume/order flow: use only if feed semantics are documented; spot XAUUSD volume is not centralized global volume.

## Non-negotiable controls
- No lookahead from unclosed bars, future swing confirmation, or higher-timeframe bars not yet closed.
- No global-sample quantiles or scalers in training features.
- No same-bar optimistic stop/target resolution; use conservative intrabar ordering where tick data is unavailable.
- Use Bid/Ask correctly and do not double-count spread.
- No brute-force search over unrestricted combinations.
- No lockbox peeking or repeated tuning on the final test period.
- No profitability claim from synthetic data, partial history, or in-sample performance alone.

## Stage log
| Stage | Status | Evidence |
|---|---|---|
| Strategy family catalogue | IN_PROGRESS | Existing experiment-register |
| Deterministic setup specifications | PENDING | Each setup needs an executable rule contract |
| Synthetic unit tests | PENDING | Test fixtures and expected event timestamps |
| Statistical protocol review | IN_PROGRESS | Infinall #01 reviewed; FreeModel #02 pending |
| Independent setup tests | BLOCKED | Await audited dataset and frozen specifications |
| Pre-registered combinations | BLOCKED | Await independent setup tests |
| OOS/robustness validation | BLOCKED | Await data and prior gates |
| Forward/paper validation | NOT_STARTED | No live deployment authorized |

## Required experiment record
For every hypothesis preserve: experiment ID, exact rules, data version/hash, timeframe/session, execution assumptions, costs, parameters/search range, splits, trade count, exclusions, expectancy in R, PF, Sharpe, drawdown, return distribution, confidence intervals, baselines, walk-forward/OOS, robustness, multiple-testing adjustment, code commit, run ID, report hash, reviewer, status, and rejection reason if applicable.

## Stage report
At the end of each stage, append a dated summary of completed work, exact evidence, failures, unresolved disagreements, decision, and next stage. Never overwrite an earlier result; use an append-only log or a new dated report.
