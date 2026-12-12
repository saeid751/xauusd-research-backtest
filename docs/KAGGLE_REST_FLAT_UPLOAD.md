# Kaggle flat XAUUSD archive transfer — requests-only uploader

Date: 2026-12-11  
Branch: `research/combined-10y-21m-backtest-2026-12-10`

## Why this path exists

The previous `scripts/kaggle_archive_pipeline.py` is a legacy pipeline for 141 `.tar.gz` research bundles and requires the Kaggle CLI. It does not match the newer flat `xauusd_all/` archive of monthly M1 files plus derived timeframe outputs. Do **not** use that old script to transfer the current flat archive.

The connected Deepnote runtime has `requests` and working Kaggle API credentials, but the `kaggle` Python package/CLI is not installed. This new uploader uses Kaggle's current REST/SDK flow directly; it does not install packages or require the CLI.

## Source and target

- Local source directory: `data/output/xauusd_all/`
- Kaggle dataset: `kbpl751/xauusd-historical-archive-20261210` (existing private dataset)
- Remote path prefix: `xauusd_all/`
- Layout: every source file directly inside the flat directory; nested folders and symlinks are rejected.
- December 2026 PARTIAL files remain separate and must not be relabelled as a complete month.

## Commands

First run a local-only inventory/dry run:

```bash
python scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all
```

Only after the flat directory has its final manifest/QC report and all required M1/timeframe outputs:

```bash
python scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

The script requires `KAGGLE_KEY` or `KAGGLE_API_TOKEN`; a legacy key also requires `KAGGLE_USERNAME`. It never prints credential values. The user-approved private dataset is the default target. No public visibility is requested.

## Transfer behavior

1. Inventory all non-empty files in the flat directory and compute local SHA-256 values.
2. Query the current Kaggle dataset file listing.
3. For an existing remote file with the same name and byte size, download it and compare SHA-256 before skipping it.
4. Upload missing or mismatched files using Kaggle's `StartBlobUpload` → signed storage upload → `CreateDatasetVersion` flow. Remote names are prefixed with `xauusd_all/`.
5. Do not set `deleteOldVersions`; old Kaggle versions are retained.
6. Add `xauusd_all/TRANSFER_MANIFEST.json` with local file names, byte sizes and SHA-256.
7. Re-list the remote dataset, compare every expected name and byte size, then download each expected file and verify its SHA-256. Kaggle may return small files raw and large files in a ZIP wrapper; the downloader handles both.

The script has a `--skip-remote-hash` option for diagnostic use only. A transfer run using that option is **not** eligible for final acceptance.

## Current code/test evidence

- `scripts/kaggle_rest_upload.py` — requests-only uploader; no Kaggle CLI dependency.
- `tests/test_kaggle_rest_upload.py` — offline tests for flat-directory gates, manifest hashes, current Kaggle SDK request payloads, raw/ZIP download responses, and resumable upload offsets.
- A live read-only check from Deepnote verified Kaggle authentication, the current six-file listing, and raw download of the 977-byte January 2025 probe CSV. This did not upload or modify the dataset.
- The previous `BadZipFile` was caused by assuming every Kaggle download response is a ZIP. Small files are returned raw; the new reader checks the ZIP signature first.
- The source archive is not present in the connected Deepnote project inventory. Therefore no real upload was started from this session.

## GitHub binary storage fallback

Do not commit the entire candle archive as ordinary Git blobs without checking sizes. GitHub enforces a 100 MB per-blob limit and a 2 GB push limit. GitHub Releases are a better binary distribution mechanism: up to 1,000 assets per release, each under 2 GiB, with no total release-size cap.

The current GitHub connector in this session can edit repository files but does not expose release creation or binary release-asset upload. The Freebuff shell has historically lacked a usable GitHub credential. Therefore the practical fallback is:

1. Preserve the source archive unchanged in Freebuff.
2. If Freebuff cannot reach Kaggle, copy the existing `xauusd_all/` directory from its local archive to a machine/workspace that has Kaggle API access; do not re-extract from Dukascopy.
3. Run the requests-only Kaggle uploader above.
4. For GitHub, package the exact same verified source bytes into release asset archive part(s), each below 2 GiB, and upload them to a dedicated GitHub Release through an authenticated local GitHub session or the GitHub Releases web UI. Keep the SHA-256 manifest with the release. Do not commit the large data payload into the code branch and do not touch `main`.

## Safety

- No raw file is rewritten, deleted or re-downloaded by this uploader.
- It publishes one new private Kaggle dataset version only after all file uploads have succeeded.
- It verifies the remote bytes after publication.
- If the local directory is missing, nested, contains empty files, or credentials are absent, it stops before publishing.
- No payment, paid storage, visibility change, GitHub main change, or PR merge is performed.

## Preparing GitHub Release assets when shell upload is unavailable

A read-only packaging helper is also available:

```bash
python scripts/package_xauusd_github_release.py --source-dir data/output/xauusd_all --output-dir release_assets/xauusd_all
```

It creates ZIP parts containing the original files under one `xauusd_all/` root, each below the configured Release-asset size cap, plus `release_manifest.json` and `SHA256SUMS.txt`. It verifies each ZIP member against the original SHA-256. It never uploads anything or modifies the source archive. Upload those generated assets to a dedicated GitHub Release through an authenticated GitHub session or the GitHub Releases web UI.
