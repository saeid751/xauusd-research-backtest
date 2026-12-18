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
- [User-submitted HSSD architecture report (2026-12-17)](method-reviews/2026-12-17-user-gpt-xauusd-hssd-architecture-report.md) — full preserved 30-section report; design proposal, not a profitability result.
- [GPT-6 critical review and project reconciliation (2026-12-17)](method-reviews/2026-12-17-gpt6-critical-review-and-project-reconciliation-fa.md) — independent technical critique, crosswalk to prior work, critical simulator/statistics gates, and recommended next actions.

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


## XAUUSD setup discovery — canonical architecture

- [معماری مرجع تلفیقی HSSD](setup-discovery-method/CANONICAL_HSSD_ARCHITECTURE_FA.md)
- [روش اجرایی و فهرست خانواده‌های ستاپ](setup-discovery-method/README.md)
- [سیاست آرشیو اصل نظرهای AI](setup-discovery-method/model-reviews/RAW_REVIEW_ARCHIVE_POLICY_FA.md)
- [گزارش بازیابی متن‌های اصلی](setup-discovery-method/model-reviews/RAW_REVIEW_RECOVERY_LOG_2026-12-18.md)

این اسناد در شاخه پژوهشی مستقل نگهداری می‌شوند؛ هیچ تغییری در `main` اعمال نشده است.
