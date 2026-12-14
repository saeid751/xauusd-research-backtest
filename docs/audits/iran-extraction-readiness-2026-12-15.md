# Iran TSETMC extraction and integrity audit — 2026-12-15

## Scope
Daily historical extraction and archive QA only. No strategy research or backtesting.

## Active extraction
- Deepnote project: `Iran Market Data Extraction QA`
- Project ID: `41581996-4632-45cc-9a41-3b63755ce5a4`
- Notebook ID: `8df8bb50232848ac9011ce2a0b6a5e9b`
- Existing run ID: `0bcfb29a-996e-42e8-8f8b-efe9ad9fa0f9`
- Last observed status: `running`
- Latest logged checkpoint: 825 / 1,000 dates, through 2009-06-16 (PASS).
- This is a resumed chunk over the existing raw root and JSONL manifest. Do not start a second extraction run.

Candidate calendar: Saturday–Thursday, Friday excluded, 2003-01-01 through 2026-12-13 (7,498 candidate dates). The source endpoint is TSETMC's daily all-instrument history endpoint. The extractor preserves one gzip JSON per date and appends a manifest entry with compressed/raw SHA-256, byte counts, row counts, status, and request attempts.

## Existing extraction design strengths
- HTTP requests have a 15-second timeout and up to three retries with backoff.
- Empty responses are explicitly classified as `NO_DATA`; failed requests are recorded as `FAIL`.
- Daily rows are checked for instrument IDs, duplicate IDs, required fields, and date consistency.
- Raw gzip artifacts are written immutably via a temporary file and no-overwrite check.
- Manifest appends are flushed and fsynced.
- Existing raw files are verified against compressed and decompressed SHA-256 before being skipped.

## Critical bug found in the pre-audit code

The old script's final block was:

```python
if args.bulk and failed == 0:
    build_instrument_master(root, Path(args.master))
```

This runs after **every** successful `--max-sessions` chunk, even when thousands of candidate dates remain unresolved. The master builder also used `os.replace(temp, output_path)`, silently overwriting the existing two-session probe master. This violates the project's own `STATUS.txt` rule that the historical master must not be rebuilt until all candidate dates have terminal PASS/NO_DATA and no unresolved dates remain.

The currently active run was started before this fix and has the old code loaded. It may still attempt to write a partial master when its 1,000-date chunk finishes. The previous master was therefore copied to a separate Deepnote safety project before that point:
- Safety project ID: `474e210c-4695-4444-8a58-5d8d64a6c37d`
- Preserved path: `data/derived/tsetmc_instrument_master.jsonl`
- Size at snapshot: 613,820 bytes.
- Snapshot SHA-256: `088c6ab2dba8efdf9ef5224f2e01decd74b406b45ee0d2035f77d09a94d77dd2`; 2,815 instrument records, each observed on the two probe dates 2026-12-12 and 2026-12-13.

The snapshot is a backup, not a certified historical master.

## Fix added for subsequent runs

The revised `scripts/iran/tsetmc_market_archive.py` now:
1. Reads the latest manifest status for every date, including FAIL entries.
2. Verifies that every candidate date has terminal PASS/NO_DATA and that the corresponding compressed/raw hashes still match.
3. Defers instrument-master construction while any candidate date is missing, FAIL, or hash-invalid.
4. Uses a new default output path `data/derived/tsetmc_instrument_master_full.jsonl` rather than the existing two-session probe path.
5. Refuses to overwrite an existing master or stale temporary file.

The revised script is saved at `scripts/iran/tsetmc_market_archive.py`; regression tests are at `tests/iran/test_tsetmc_market_archive.py`.

## Regression verification
In the isolated safety/QA project:
- Python compile: PASS.
- 5 regression tests: PASS.
- Run ID: `07858506-ef11-416a-97ad-c9a2b8baddf4`.
- Tests cover latest manifest status (including FAIL), all-date terminal coverage, raw hash verification, missing/corrupt dates blocking master generation, and refusal to overwrite an existing master.

## Remaining work
1. Continue monitoring the existing run `0bcfb29a-996e-42e8-8f8b-efe9ad9fa0f9`; do not duplicate it.
2. After it stops, inspect the final summary and the manifest from a fresh process.
3. Check whether the old loaded process wrote a partial master. If so, label it partial/untrusted; the pre-run two-session master remains preserved in the safety project.
4. Reconcile all 7,498 candidate dates, raw-file inventory, manifest duplicates/orphans, PASS/NO_DATA/FAIL counts, and SHA-256.
5. Only after every candidate date has a verified terminal status, build the full instrument master to the new no-clobber path and read it back independently.
6. Only after complete extraction and QA may the data be considered for backtesting.

No raw file was deleted, overwritten, or re-downloaded during this audit. No merge to `main` was performed.
