# Research Hub — Multi-Market Quant Research

**Status date:** 2026-12-15  
**Purpose:** A reusable, evidence-based research framework for historical market data, strategy research, backtesting, and cross-market expansion.

This hub is the durable project memory. Record decisions, data lineage, experiments, model reviews, failures, and reusable lessons here so future markets do not repeat already validated setup work.

## Current priority

1. Complete and audit the XAUUSD historical archive.
2. In parallel, prepare the strategy catalogue, deterministic signal specifications, and reusable research code.
3. Do not publish strategy profitability claims until the required historical data is complete, audited, and tested out-of-sample.
4. After the XAUUSD pipeline is proven, reuse it for other markets with a one-time instrument/source compatibility check rather than repeating unnecessary trial downloads.

## Navigation

- [Current XAUUSD status](current-status.md) — reported data coverage, verification results, unresolved issues, and next gates.
- [Raw M1 audit runbook](raw-m1-audit-runbook.md) — one-run procedure, safety boundaries, outputs, and scope limitations.
- [System architecture](architecture.md) — reusable data, research, backtest, and storage design.
- [Model routing](model-routing.md) — provisional task-to-model assignments and independent review protocol.
- [Lessons learned](lessons-learned.md) — mistakes, validated decisions, and reusable operational rules.
- [Market roadmap](market-roadmap.md) — XAUUSD first, then Dow Jones, EURUSD, Nasdaq, Iran equities, and crypto.
- [Experiment register](experiment-register.md) — strategy hypotheses, test status, metrics, and evidence.
- [Method-family review](method-reviews/2026-12-15-method-family-review.md) — individual review of the method catalogue and the user's combined multi-timeframe hypothesis.
- [Discovery-engine critical findings](method-reviews/2026-12-15-discovery-engine-critical-findings.md) — seven additional requirements: unique-event statistics, dual discovery tracks, delayed-entry robustness, negative controls, path-aware bootstrap, OTC volume semantics, and sealed validation governance.
- [Independent protocol audit](method-reviews/2026-12-15-independent-protocol-audit.md) — code defects in the supplied simulator/statistical helpers, project-specific conflicts, and corrections required before implementation.
- [Independent reviewer 2](method-reviews/2026-12-15-independent-reviewer-2.md) — ATR-normalized Matrix Profile discovery, staged Close/OHLC pipeline, statistical proposals, threshold cautions, and comparison with the first audit.
- [Independent reviewer 3](method-reviews/2026-12-15-independent-reviewer-3.md) — six-layer research architecture, episode/portfolio inference, null controls, and audit of the supplied G4/G5/PSR-DSR/PBO/WFE reference code.
- [Independent reviewer 4 — PRISM](method-reviews/2026-12-15-independent-reviewer-4-prism.md) — six-stage discovery/evaluation workflow, execution-cost audit, DST, power and threshold reconciliation.
- [G4 simulator v2 report](simulator/G4_SIMULATOR_V2_REPORT.md) — Bid/Ask-aware single-trade simulator, execution assumptions, 20 unit tests and remaining limitations.
- [G4 simulator implementation](simulator/g4_execution.py) — isolated execution engine; not yet approved as a portfolio backtester.
- [G4 v2 review checkpoint](simulator/G4_V2_REVIEW_CHECKPOINT.md) — preserves the current baseline and records that completion resumes after the user's additional independent reviewer feedback.

## Status vocabulary

- `PLANNED`: specified, not implemented.
- `IN_PROGRESS`: active work, incomplete.
- `BLOCKED`: waiting on a concrete dependency.
- `DATA_PARTIAL`: some data exists, coverage is not complete.
- `DATA_AUDITED`: coverage and quality checks have passed for the declared scope.
- `RESEARCH_READY`: data and deterministic strategy specifications are ready for formal testing.
- `VALIDATED`: survives the documented out-of-sample and robustness checks.
- `REJECTED`: failed the predeclared acceptance criteria.

A status must never be upgraded based only on an AI opinion or a summary without reproducible evidence.

## Evidence standard

Every important result should include:
- exact market, instrument, venue/feed, timeframe, date range, timezone;
- source and retrieval/version details;
- row counts, missing intervals, duplicates, invalid OHLC, and Bid/Ask or venue-specific coverage;
- code/script version and commit;
- reproducible command or procedure;
- report path and file hash where applicable;
- known limitations and independent review status.

Large raw data files belong in a versioned data archive or release/object storage, not as huge text files in Git commits. GitHub should retain code, manifests, schemas, reports, experiment definitions, and verified asset links/hashes.

## Current repository

This hub lives in `saeid751/xauusd-research-backtest`. The current default branch is `main`. The repository connection currently reports write permission, but large binary Release uploads and cloud-workspace file transfer must be verified separately.

- [Independent reviewer 5](method-reviews/2026-12-15-independent-reviewer-5.md) — causal motif-to-event-study-to-trading-rule pipeline, matched baselines, point-in-time feature availability, dependence-aware inference, and sealed Lockbox governance.

- [جمع‌بندی نهایی پنج نظر مستقل](method-reviews/2026-12-15-consolidated-five-reviewers-final-opinion.md) — تصمیم پیشنهادی درباره معماری دو مسیر Close/OHLC، event study، estimandها، multiple testing، bootstrap، Lockbox و ممیزی تکمیلی G4 v2.
