# XAUUSD → Kaggle: single transfer handoff

**This is the only operational Kaggle handoff.** Use only the selected destination below.

## Destination

- Kaggle dataset: `kbpl751/xauusd-historical-archive-20261210`
- Remote prefix: `xauusd_all/`
- Existing source in Freebuff: `data/output/xauusd_all/`
- Required layout: one flat root; preserve source bytes and filenames.

## Root cause established on 2026-12-11

The user's Kaggle credentials are valid. Do **not** ask the user to provide the token again.

### Kaggle authentication works in Deepnote

The connected Deepnote project has both `KAGGLE_USERNAME` and `KAGGLE_KEY` set. A fresh live run authenticated with the current `KGAT_` bearer token and returned HTTP 200 from Kaggle. It listed and downloaded the existing dataset files successfully.

Evidence:
- Run `c4bf4331-3fee-456f-ba2f-902c0ff1c96c`: `KaggleRestClient.from_environment()` PASS; 6 remote files; raw CSV download PASS.
- Run `719cb9f9-2f89-4683-bb6a-f7cc226676ae`: bearer auth PASS; manifest, status and CSV downloads all HTTP 200.
- Run `2cb5c32b-3289-4d51-9fae-16ca2c5b5307`: remote manifest and audit metadata read successfully.

### The source archive is absent from Deepnote

The same fresh Deepnote run checked all three expected source locations:
- `data/output/xauusd_all/`: absent
- `data/archive/xauusd/monthly/`: absent
- `data/raw/dukascopy/`: absent

The latest Freebuff reports say the 1.17 GiB flat archive exists in its workspace, but prior Freebuff runtime checks reported `KAGGLE_USERNAME`, `KAGGLE_KEY` and `KAGGLE_API_TOKEN` missing there. The credentials therefore exist in the Deepnote runtime but have not been exposed to the Freebuff process that holds the archive. This is an environment/secret-injection boundary, not an invalid Kaggle token.

### Current Kaggle dataset is not the archive

Live read-only listing returned exactly 6 files (no next page):
- `xauusd/2025/01/STATUS.json` — 1,355 bytes
- `xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2026-12/manifest.json` — 682 bytes
- `xauusd/AUDIT_CONSISTENCY.md` — 1,535 bytes
- `xauusd/manifest.csv` — 4,135 bytes

The two January CSVs are identical, 20-row probe samples, explicitly marked `INVALID_SAMPLE_DO_NOT_USE`. The 4,135-byte manifest has only 9 metadata rows for 2026-03 through 2026-11 and describes M1/M5; it is not the monthly data itself. The December manifest is BID-only, M1/M5, 2026-12-01 through 2026-12-04. No full 283-month archive or complete six-timeframe dataset is present on Kaggle.

## Timeframe validation status

The Freebuff report says the 283-month M1 archive has 283 QC PASS months and fresh SHA256 matches. It reports that M5/M15/H1/H4/D1/W1 were generated, but only five representative files were checked. Full all-283-month validation for all six derived timeframes is **not evidenced**. Exact parser skipped-row count is also still missing. Do not certify the full archive as six-timeframe BACKTEST-READY yet.

## Correct uploader

Use the requests-only uploader already in this branch:
`scripts/kaggle_rest_upload.py`

It supports `KAGGLE_KEY` or `KAGGLE_API_TOKEN`; a current `KGAT_` token is sent as Bearer auth. It does not need the Kaggle CLI or Kaggle Python package. Do not use the legacy `scripts/kaggle_archive_pipeline.py`, which expects a different 141-tarball layout under `data/archive/xauusd/monthly/` and requires the Kaggle CLI.

Once the existing archive and valid credentials are available in the **same** runtime, run:

```bash
python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

The default target is already the single dataset above. Keep remote hash verification enabled. The uploader creates a new version without deleting old versions.

## Required Freebuff-side action

The Freebuff agent must diagnose why project secrets that the user has already supplied are not visible to the actual shell/process. It must:
1. Check only whether `KAGGLE_KEY`, `KAGGLE_API_TOKEN`, and `KAGGLE_USERNAME` are present; never print values.
2. If a `KGAT_` token is present under either token variable, test the dataset metadata endpoint with Bearer auth and report only HTTP status.
3. If the variables are missing, inspect the platform's secret-to-runtime binding and restart/recreate the execution runtime if required. Do not ask the user to resend the token.
4. Keep `data/output/xauusd_all/` unchanged; do not re-extract, re-download, rename, delete, or rebuild the market data.
5. After auth returns HTTP 200, run the uploader above and verify every remote name, size and full SHA256 against the local manifest.
6. Record exact loader skipped-row count and run memory-bounded M5/M15/H1/H4/D1/W1 validation across all 283 months before marking the archive fully ready.

## Status

**KAGGLE AUTHENTICATION: PASS IN DEEPNOTE. FREEBUFF SECRET INJECTION: NOT VISIBLE IN PRIOR RUNTIME REPORTS. SOURCE ARCHIVE: PRESENT IN FREEBUFF BY USER-SUPPLIED REPORT, ABSENT FROM DEEPNOTE. KAGGLE REMOTE: ONLY 6 PROBE/METADATA FILES. ACTUAL FULL ARCHIVE UPLOAD: NOT STARTED. ALL-MONTH SIX-TIMEFRAME VALIDATION: NOT COMPLETE.**

No payment, paid storage, visibility change, remote deletion, raw-data overwrite, `main` modification or PR merge is authorized.
