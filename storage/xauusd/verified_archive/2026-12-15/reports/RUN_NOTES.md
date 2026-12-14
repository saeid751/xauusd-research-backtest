# How to read this folder

This folder holds one audit run only.

## Current run

- Run id: `20261214T213756Z`
- Directory: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/`
- Start here: `run_20261214T213756Z/FINAL_REPORT.md`
- Machine check of every artifact: `run_20261214T213756Z/artifacts_manifest.json`

`LATEST_RUN.json` in this folder points to the same directory.

## Rules this folder follows

1. One run = one directory. A new run deletes the previous run directory, so two
   runs never publish two sets of numbers for the same archive.
2. An aborted run leaves no directory behind.
3. Copies of these artifacts are never kept loose in this folder. Only
   `LATEST_RUN.json` and this note stay here.
4. Every file the run publishes is recorded in `artifacts_manifest.json` with its
   real size and SHA-256. The manifest is written last and then re-read from disk.
   `FINAL_REPORT.md` cannot hold its own hash, so its hash is in the manifest.
5. `data/output/xauusd_all/` is read only. The run hashes the whole tree before and
   after and records the comparison in `source_integrity.json`.
6. Nothing is uploaded to Kaggle and nothing is published.

## What the current run covers

- 4650 source files hashed, including all 3950 parquet files
- 568 M1 files re-read independently (568 match)
- 3062 gaps classified; 118 remain unresolved (no evidence)
- 26 derived parquet files missing (12 for 2015-07, 14 for 2026-12), named in the
  derived register
- Verdict: structural **PASS**, temporal **INCOMPLETE**, overall **NEEDS_REVIEW**
