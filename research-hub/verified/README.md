# Verified Code & Workflow Index

**Purpose:** Preserve working code snapshots and verified procedures so future work can reuse them instead of repeating failed experiments.

## 1. Known-good baseline snapshot

- Reference branch: `archive/known-good-baseline-2026-12-06`
- Exact commit: `d495693bc6f8b6859e443f2f4643469183ce61b3`
- Verification: GitHub Actions run **#116** completed successfully.
- Matrix: Python **3.11** and **3.12** both passed.
- Test suite output: **40 tests**, successful in both matrix jobs.
- Run URL: https://github.com/saeid751/xauusd-research-backtest/actions/runs/47625554441
- This is a reference snapshot only. It is not merged into `main`.

The branch is based on the exact commit tested by run #116. Do not silently replace this baseline with a newer branch head.

## 2. Important code and test files in this snapshot

| Purpose | Path | Blob SHA |
|---|---|---|
| Protected Freebuff yearly/monthly runner | `scripts/freebuff_xauusd_yearly.py` | `4d791cfec96a94b3180886f7e8c044a970fd85b3` |
| Raw M1 archive audit | `scripts/audit_raw_m1_archive.py` | `9f20c2e87226d5ffc3fb04a2ee39e5787ee8cfb8` |
| Existing-data validator | `scripts/validate_existing_data.py` | `1352c86450c73fe590e4fdc28a21b98e549f5366` |
| Month planner | `scripts/plan_months.py` | `09fc2e9a4fafb71dd15ecbf4ee72bb39317e05a0` |
| Extraction logic tests | `tests/test_extraction_logic.py` | `a12983e4295100374e8b982000373e1de20ff9ea` |
| Freebuff runner tests | `tests/test_freebuff_runner.py` | `a8d2c2071643b268b7c316793dbde907fbfd78a2` |
| Session calendar tests | `tests/test_market_sessions.py` | `d24ff37b8092e2717749d5c6e64ebe1c3dab673c` |
| Resampling completeness tests | `tests/test_resample_completeness.py` | `06a953f6afa853e10b9392b27706b43352b9edc7` |
| Strict archive audit tests | `tests/test_strict_archive_audit.py` | `5cd86a2a822a12f860aca6d1f2ee6bdbd35e558d` |
| Pipeline contract tests | `tests/test_pipeline_contract.py` | `4ec33bc8a72cae22a9b3053a555b18203a8007b4` |
| Persian Freebuff runbook | `docs/FREEBUFF_XAUUSD_RUNBOOK_FA.md` | `3abeaac1e80cb3471d61167ab477850570029a7f` |

## 3. Verified safe operating rules

- Use `--plan-only` first. The regression test confirms this does not invoke the download runner.
- A real download requires explicit `--confirm-download`.
- The runner plans monthly partitions and supports a 120-month plan for a ten-year interval.
- The runner rejects M1 requests before the documented provider M1 history boundary.
- Keep Bid and Ask separate in raw storage.
- Preserve original CSV files; never overwrite or silently deduplicate raw data.
- Keep monthly manifests and record SHA-256, timestamps, row counts, gaps, and quality status.
- A partial CSV produced after a non-zero provider exit must not be accepted as a successful download.
- A missing CSV after a nominally successful provider call must not automatically be treated as confirmed no-data.
- Do not certify the archive or start profitability backtests until coverage and market-calendar gaps have been audited.
- Do not start a large extraction merely because planning and unit tests pass.

## 4. Important verification boundary

Run #116 proves that the exact baseline commit above passed its 40-test CI suite on Python 3.11 and 3.12. It does **not** prove that a complete historical extraction succeeded, that the archive is complete, or that a strategy is profitable.

The January 2025 Bid/Ask sample previously reported in the Freebuff workspace is a separate existing data artifact. Do not re-download it just because the code baseline is being reused.

## 5. Newer branch regression — do not treat as green

The later branch head `fix/yearly-extraction-foundation` at commit
`2a3e1aeedcda42640d898eb1611e9fa532a8e90c` failed both CI matrix jobs:

- Run #120 (push): failed.
- Run #121 (pull request): failed.
- Both Python 3.11 and 3.12 jobs failed.
- Observed failures include missing `source_m1_count` in resampling output, absent `_file_overlaps_range`, incorrect partial-download classification, incorrect no-data classification, long-gap classification failures, logging handler failure, and an argparse error in a manifest-related test.

Failure logs:
https://github.com/saeid751/xauusd-research-backtest/actions/runs/47668132200

Do not copy the failing newer implementations over the known-good baseline without fixing the regressions and obtaining a new green CI run.

## 6. Freebuff / GitHub connection lessons

- GitHub integration API write/read-back was previously demonstrated with a small text probe on branch `test/quarterly-extraction-foundation`; commit:
  `cb80d22632e44d4fe25dbb825d2c0bf33fe15511`.
- Local terminal `git push` in the Freebuff shell was not available because no usable Git credential was injected there. This does not mean the GitHub integration itself lacks write permission.
- Do not print or expose credentials. Use the supported server-side integration path for small text files.
- This successful text write does not prove that the integration can transfer large binary CSV files.

## 7. Storage decision status

- Cloudflare R2 is a candidate S3-compatible object store, not yet connected or tested from Freebuff.
- A real R2 bucket, R2 subscription, and scoped S3 credentials are required before direct S3 upload can work.
- Do not claim R2 connectivity or transfer success until a small test object has been uploaded, read back, and checksum-verified.
- Do not upload Dukascopy data until source licensing/redistribution terms and account/payment feasibility have been checked.
- Keep the storage adapter provider-neutral so R2 or another S3-compatible backend can be selected without rewriting the research engine.

## 8. Required procedure for future additions

1. Inspect this index and the exact reference branch before reusing code.
2. Check current branch/commit and relevant CI status.
3. Reuse a green, hash-identified baseline; do not reconstruct code from chat snippets.
4. Make changes on a separate branch, never directly on `main`.
5. Run the full test suite in the project environment and obtain green CI.
6. Only then mark the new version as verified and add its commit, file hashes, test run URL, and limitations here.
