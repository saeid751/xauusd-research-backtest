# PA-M10-EXP0001 — Tick-activity VPA proxy portfolio

Status: COMPLETED_PROVISIONAL — NOT_APPROVED. Results review: ../../../03_METHOD_RESULTS/M10_VOLUME_PRICE_ACTION/PA-M10-EXP0001/RESULTS_REVIEW.md. Workflow 52835465342; artifact 18275527595.

## Objective
Test five independently named price-response/tick-activity hypotheses on the existing LiteFinance XAUUSD_l M1 archive. This is a broker tick-activity proxy, not a traded-volume strategy.

## Frozen method
See ../METHOD_CONTRACT.md. Thresholds, families, splits, execution and limitations are frozen before full-data execution.

## Required outputs
- source manifest with SHA-256 for all 108 DEV/VAL monthly files;
- event signal counts by family;
- trades.csv, equity_curve.csv, metrics.csv;
- trade QA with zero violations;
- DEV-only bootstrap/Holm review;
- VAL descriptive results, not used for selection;
- explicit NOT_APPROVED verdict unless the complete global validation gates pass.

## Acceptance and rejection
Any missing month, invalid tick_volume, noncausal signal, split leakage, stop/session/daily-risk violation, or failed test invalidates the run. No threshold relaxation is allowed to force a pass.

## Run evidence
To be appended after execution; no result is claimed at preregistration time.
