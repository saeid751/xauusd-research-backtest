# Extraction Failure Lessons and Mandatory Validation Gates

**Recorded:** 2026-12-17  
**Scope:** XAUUSD Dukascopy M1 extraction and archive certification. These lessons must also inform future data-extraction code reviews; market-specific thresholds must be defined from each instrument's own trading calendar rather than copied blindly.

## Why this record exists

The December 2026 archive review found that a byte-integrity-valid archive can still contain material time-coverage gaps. The raw files were structurally readable and their hashes/read-back checks could pass, while temporal completeness remained blocked. The archive must therefore never be described as fully validated or backtest-ready based only on successful download exit codes, row floors, hashes, or archive read-back.

This is a recorded engineering failure and a mandatory regression-prevention requirement, not evidence that every missing minute is a provider-side extraction defect.

## Confirmed weaknesses in the reviewed implementation

1. **Empty-response retry was not enabled in the reviewed CLI invocation.** The `scripts/download_xauusd.py` command passed `--retries 3` and `--rate-limit-retries 3`, but did not pass Dukascopy-node's `--retry-on-empty`. The library documents empty data responses separately from ordinary request failures. Ordinary retries must not be assumed to retry an empty response.
2. **The extractor did not enforce the session-coverage policy before accepting a monthly file.** `docs/DATA_POLICY.md` requires at least 99.5% of DST-aware expected tradable-session minutes and no missing expected-session run longer than 10 minutes. The reviewed `validate_csv_file` enforced structural checks and a coarse minimum row floor, but did not calculate or enforce those temporal conditions. A partial month can exceed 10,000 rows and still contain material intraday gaps.
3. **Archive verification proved integrity, not completeness.** The complete-archive builder verifies file inventory, bytes, hashes, rows, timestamp order/bounds and related manifest consistency. Those checks establish that the archived bytes match the selected source files; they do not prove that the source files contain every expected tradable minute.
4. **A successful process/CSV is not sufficient evidence.** A provider may return a syntactically valid but partial response. Empty-response retry does not repair partial non-empty responses; coverage and gap checks must detect those separately.

## Mandatory rules for future extraction code

### A. Separate the validation layers

Every extraction pipeline must report distinct outcomes for:

- **Transport:** request/process success, HTTP/provider errors, rate limits, retries, empty responses and timeouts.
- **Structural validity:** schema/header, parseability, finite numeric values, OHLC geometry, nonnegative volume, timestamp units, ordering, duplicates and requested-range bounds.
- **Temporal completeness:** expected-session coverage, missing-minute runs, session boundaries, holidays, DST transitions and partial-window handling.
- **Cross-stream consistency:** BID/ASK timestamp overlap and side-specific anomalies where applicable.
- **Storage integrity:** exact file inventory, byte size, SHA-256, manifest consistency and independent read-back.
- **Research readiness:** explicit certification decision based on all required prior layers; never infer it from storage success.

A PASS at one layer must not silently imply PASS at another.

### B. Enforce the declared calendar policy in code

- Generate expected timestamps from the instrument/provider-specific, timezone-aware trading calendar, including DST and documented holidays/maintenance breaks.
- Compare observed timestamps against that expected set for each file and each side.
- Enforce the configured coverage threshold and maximum missing expected-session run from the policy before accepting or promoting a file.
- Treat the first/last partial source windows explicitly; do not apply full-month assumptions to partial periods.
- Record every missing run with UTC start/end, duration, side, session classification, calendar rule and evidence/source.
- Unknown or unclassified in-session gaps are blockers. Do not relabel them as holidays or normal closures merely to obtain PASS.
- Do not forward-fill, interpolate, synthesize or silently drop missing candles.

For the current XAUUSD policy, the documented limits are **at least 99.5% expected-session-minute coverage** and **no missing expected-session run longer than 10 minutes**. These are XAUUSD policy values, not universal defaults for equities, crypto or other instruments.

### C. Handle empty and partial provider responses separately

- Pin the provider client version and explicitly configure the documented empty-response retry behavior (for Dukascopy-node, review and use `--retry-on-empty` where supported).
- Keep ordinary transient/rate-limit retries as separate controls; do not assume they cover empty responses.
- Treat a valid but incomplete non-empty CSV as a temporal-validation failure and trigger only a bounded, targeted retry/re-fetch policy.
- Record attempts, command/configuration, provider response/error, exit code, output row count, coverage and final classification.
- A zero-row response is not proof of a legitimate no-data period. Require independent calendar/provider review before classifying it as a valid no-data window.

### D. Make promotion atomic and non-destructive

- Download into a unique temporary/staging path, never directly over the canonical raw file.
- Validate transport, structure, temporal coverage and cross-stream consistency before promotion.
- Preserve the prior file and its SHA-256 before any authorized replacement; quarantine rather than delete rejected candidates.
- Keep canonical raw source files immutable unless the user explicitly authorizes a repair/replacement workflow.
- Never launch a full-history re-download to investigate a small number of gaps. Start with a minimal targeted probe and expand only when evidence justifies it.
- A repair must produce before/after manifests, timestamp-level diffs and unchanged-source proofs for files not in scope.

### E. Make archive certification coverage-aware

- Retain byte-level SHA-256 and independent read-back checks.
- Add a temporal-completeness summary to the archive manifest/report, or link it to a versioned audit artifact tied to the exact source-file hashes.
- The verifier must reject or clearly mark an archive as **integrity PASS / temporal BLOCKED** when expected-session gaps remain unresolved.
- Never use labels such as "complete", "validated", "ready for backtest" or equivalent without stating exactly which validation layers passed and which remain blocked.

## Required regression-test matrix

Future changes to extraction/validation code must include tests for at least:

1. A full, valid month with correct expected-session coverage.
2. A structurally valid, non-empty month above the row floor but with an in-session gap longer than the configured maximum — must fail temporal validation.
3. A month below the configured coverage threshold — must fail.
4. An empty provider response followed by a successful retry — attempt history must be retained.
5. Repeated empty responses — must fail closed, not become a valid no-data month automatically.
6. A partial non-empty response with process exit code zero — must fail temporal validation.
7. A legitimate weekend/maintenance break and documented holiday — must not be counted as an in-session missing gap.
8. DST transition and session-boundary cases, including exact close-boundary minutes.
9. BID/ASK timestamp mismatch beyond the configured overlap tolerance — must fail or remain explicitly blocked.
10. Duplicate, unordered, malformed, out-of-range and invalid OHLCV rows — must fail structural validation.
11. Failed validation — canonical raw file and its SHA-256 must remain unchanged.
12. Archive SHA/read-back success with an unresolved temporal gap — archive status must remain temporally blocked.

Tests must exercise the real validation functions and promotion path, not only isolated helper functions. Do not weaken thresholds or remove failing assertions to make CI green.

## Current incident facts to preserve

- The reviewed XAUUSD archive contained 566 monthly-side CSV files (283 BID + 283 ASK), covering 2003-05 through 2026-11, with 20,729,298 rows in total. Reported hash/read-back integrity does not certify temporal completeness.
- The audit identified 4,885 expected-open missing minutes per side under the current modeled calendar, plus unresolved historical/pre-launch provenance and unresolved live gaps. The 21 live unresolved gap runs (625 minutes per side) and 77 session-end expected-open minutes require separate evidence-based treatment; do not automatically attribute them all to downloader failure.
- The 2003–2011 pre-launch history remains unverified against a sufficiently evidenced historical session calendar. Do not infer that all such gaps are extraction bugs.
- The 17 zero-volume, non-flat rows per side in July 2015 remain a separate unresolved volume-semantics issue. Do not "fix" them by rewriting raw data.
- The raw archive SHA-256 recorded for the complete bundle is `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`. Any future investigation must verify that the canonical source remains unchanged unless an explicitly approved repair is performed.

## Mandatory pre-code checklist

Before writing or changing any downloader, parser, archive builder, restore tool or backtest loader:

- Read this document and `docs/DATA_POLICY.md`.
- Inspect the current implementation and existing tests; do not assume prior code already enforces a documented policy.
- Identify exactly where transport, structural, temporal, cross-stream and storage checks execute.
- Add a failing regression test for the discovered failure before or alongside the fix.
- Keep raw data immutable and use a separate branch.
- Run targeted tests, the full relevant test suite, static/compile checks and an end-to-end fixture covering a valid-but-incomplete response.
- Verify the source-file hashes and working-tree/branch state before and after.
- Report validation layers independently; do not claim readiness while any required gate is blocked.

## Evidence and status

- Reviewed branch at time of recording: `research/xauusd-complete-archive-audit-2026-12-17`
- Reviewed branch HEAD: `8fb65d7e658dd5754b2a6f18cf073c5fd750978a`
- Reviewed extractor path: `scripts/download_xauusd.py`
- Policy path: `docs/DATA_POLICY.md`
- Archive builder path: `scripts/build_xauusd_complete_data_archive.py`
- This document records the failure analysis and future mandatory safeguards. It does **not** claim that the downloader has already been fixed, that missing candles have been recovered, or that the archive is backtest-ready.
