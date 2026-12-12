# XAUUSD transfer fallback audit — 2026-12-11

## Decision

**Transfer path repaired in code; actual archive transfer is still blocked by source-file availability in the connected execution workspace.** The user reports that all derived timeframes are complete and ready. This audit did not rebuild timeframes or re-extract any market data.

## 1. Live Deepnote and Kaggle preflight

Connected project: `XAUUSD Research & Backtest`  
Project ID: `e76277dc-32f9-47d4-9b37-8b58ba50c077`  
Notebook ID: `0c781546d1af4f098456f3ef6db2af61`

Latest read-only runtime preflight (Deepnote run `ce7e1d3e-ef71-4432-9bad-9cfe58ae4010`):

| Check | Result |
|---|---|
| `data/output/xauusd_all/` | NOT PRESENT |
| `data/archive/xauusd/monthly/` | NOT PRESENT |
| `data/raw/dukascopy/` | NOT PRESENT |
| Kaggle CLI | NOT INSTALLED |
| Kaggle Python package | NOT INSTALLED |
| Python `requests` | AVAILABLE |
| `KAGGLE_USERNAME` | SET |
| `KAGGLE_KEY` / `KAGGLE_API_TOKEN` | SET |

The live Kaggle API read-only check from Deepnote succeeded using the existing credentials (run `8689d894-c711-4d20-b38a-5fafa5c01230`):
- Existing private dataset: `kbpl751/xauusd-historical-archive-20261210`.
- HTTP 200; exactly six files; no next page.
- Existing January 2025 BID/ASK probes remain 977 bytes each and are invalid 20-row samples; they are not research data.
- A 977-byte CSV download returned raw CSV bytes, not a ZIP wrapper. Its SHA-256 was `4201bfc51a75ca8011b42a1d9778bfe02b654e1dd2b2e753ee1c4ee30a5746c2`.
- No Kaggle dataset version was created or modified.

## 2. Transfer blocker identified and addressed

The legacy `scripts/kaggle_archive_pipeline.py` is incompatible with the current archive handoff:
- It expects 141 old `.tar.gz` bundles, rather than the reported 283-month flat CSV archive plus derived timeframe outputs.
- It requires the Kaggle CLI, which is not installed in the connected Deepnote runtime.
- It expects `data/archive/xauusd/monthly/`, which is absent in that runtime.

A new uploader was added instead:

- `scripts/kaggle_rest_upload.py`
- `tests/test_kaggle_rest_upload.py`
- `docs/KAGGLE_REST_FLAT_UPLOAD.md`

It uses the current Kaggle SDK REST flow with the already available `requests` package:
1. inventory the exact flat source directory and calculate SHA-256;
2. compare existing remote file names/sizes and hash-check same-size remote files;
3. upload only missing/different files using the Kaggle blob-upload flow;
4. create one new version of the existing private dataset without deleting old versions;
5. place files under `xauusd_all/<filename>`;
6. add `xauusd_all/TRANSFER_MANIFEST.json`;
7. verify remote names, byte sizes and full SHA-256 readback.

No credential values are printed. Actual publication requires the explicit `--execute` flag. No package installation is required.

The prior `BadZipFile` was traced to an incorrect assumption that every Kaggle file-download response is ZIP. The new reader detects ZIP by file signature and also supports raw small files.

## 3. GitHub manual/binary fallback

A second helper was added:

- `scripts/package_xauusd_github_release.py`
- `tests/test_package_xauusd_github_release.py`

It packages the existing flat archive into ZIP parts, each below a configurable 1.8 GiB default cap, preserving every file under a single `xauusd_all/` archive root. It verifies each ZIP member against its original SHA-256 and emits `release_manifest.json` and `SHA256SUMS.txt`. It never modifies source files and does not upload anything.

GitHub Releases are the appropriate binary route rather than regular Git commits: GitHub documents up to 1,000 assets per release, each under 2 GiB, with no total release-size cap. Regular Git blobs are limited to 100 MB and a single push is limited to 2 GB. The current connected GitHub tool set does not expose release creation or binary release-asset upload; the connected Freebuff shell has historically lacked an authenticated GitHub credential. Therefore, if Freebuff cannot publish Release assets itself, the package helper prepares verified assets for upload through an authenticated local GitHub session or the Releases web UI.

## 4. Tests

Deepnote run `1ad1f331-48d4-452b-943f-f606af37aced`:
- Both transfer scripts compile: PASS.
- Kaggle REST uploader tests: 8/8 PASS.
- GitHub Release packaging tests: 3/3 PASS.
- Total targeted tests: **11 passed, 0 failed**.

The tests cover flat-root enforcement, zero-byte rejection, manifest hashes, Kaggle SDK request payloads, dataset version creation without deleting old versions, raw/ZIP download handling, resumable upload offsets, release packaging, member hash verification and release-size guardrails.

A subsequent full repository compile/test run completed successfully in Deepnote run `4b74385a-849a-4f65-bfda-bc1d9c8325f7`: `compileall` exit 0; **93 tests passed, 0 failed** in 25.880 seconds. The console contains an ERROR-level line emitted by an expected negative-path test; the unittest process exited 0 and the suite ended `OK`.

A live Kaggle write/upload was intentionally not attempted because the source archive is absent from the connected Deepnote workspace. The uploader's actual remote write path is therefore code- and unit-tested, not yet live-upload-tested.

## 5. Exact next action

Run the new Kaggle uploader in the existing Freebuff workspace that contains the user's completed archive; do not rebuild timeframes or re-extract data:

```bash
python scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all
python scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

If Freebuff cannot access Kaggle from its shell, copy the existing archive bytes from its local archive into the same flat source directory in an environment where the existing Kaggle credentials are available, then run the uploader. For GitHub, prepare Release parts:

```bash
python scripts/package_xauusd_github_release.py --source-dir data/output/xauusd_all --output-dir release_assets/xauusd_all
```

Then upload the ZIP parts, release manifest and checksums to a dedicated GitHub Release. Do not commit the binary archive to `main`.

## Current status

- User-reported timeframe completion: **accepted as the current handoff premise; not independently visible in Deepnote**.
- New requests-only Kaggle uploader: **implemented; 8 targeted tests pass**.
- GitHub Release packager: **implemented; 3 targeted tests pass**.
- Live Kaggle read-only auth/list/download: **PASS**.
- Actual Kaggle upload: **NOT STARTED; source directory absent from connected Deepnote**.
- Actual GitHub Release upload: **NOT STARTED; release-asset upload action/credential unavailable in connected tools**.
- No raw files were downloaded from Dukascopy, deleted, overwritten or modified. No payment, paid storage, visibility change, `main` change or PR merge occurred.
