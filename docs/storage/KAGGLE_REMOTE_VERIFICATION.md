# Kaggle remote archive verification

## Dataset

- Dataset: `kbpl751/xauusd-historical-archive-20261210`
- Owner authentication: verified through the existing Deepnote `KGAT_` credential; dataset metadata and file-list API returned HTTP 200.
- Manifest: `TRANSFER_MANIFEST.json`
- Manifest prefix: `xauusd_all`
- Manifest data files: 697
- Manifest source bytes: 1,254,594,690

## Read-only findings (2026-12-11)

The complete Kaggle file listing was paginated through 35 pages.

| Check | Result |
|---|---:|
| Remote files including transfer manifest | 698 |
| Remote data files | 697 |
| Remote data bytes | 1,254,594,690 |
| Missing manifest entries after name normalization | 0 |
| Extra remote data files | 0 |
| Size mismatches after name normalization | 0 |
| Monthly M1 Bid/Ask files | 566 |
| Tar archives in manifest | 121 |

Kaggle's listing presents the files at dataset root rather than with the manifest's `xauusd_all/` prefix. It also exposes 121 `.tar.gz` manifest names with a `.bin` suffix. The verification code maps these observed representations back to their manifest names and checks byte sizes. No remote file was renamed or changed by this audit.

## SHA-256 spot checks

These remote downloads matched both the manifest byte size and SHA-256:

- `xauusd-2016-12.tar.gz`, served remotely as `xauusd-2016-12.tar.gz.bin`: 894,191 bytes; SHA-256 matched.
- `XAUUSD_2003-05_M1_ASK.csv`: 1,373,516 bytes; SHA-256 matched.
- `XAUUSD_2003-05_M1_BID.csv`: 1,373,911 bytes; SHA-256 matched.

This is a spot check only. All 697 files have not yet had their contents downloaded and hashed.

## Safe verification command

The verifier is read-only. It does not upload files, create dataset versions, change visibility, or modify source data.

Size/name inventory only (no bulk file download):

```bash
python scripts/kaggle_remote_verify.py
```

Full SHA-256 verification downloads the full archive sequentially and is opt-in:

```bash
python scripts/kaggle_remote_verify.py --verify-hashes
```

The latter may download approximately 1.25 GB and should not be run without explicit approval. A Kaggle HTTP 429 stops the run; the script does not hammer the API with automatic retries.

## Current status

- Remote inventory and byte-size reconciliation: verified.
- SHA-256 for the three listed samples: verified.
- SHA-256 for every file: pending.
- Physical folder prefix `xauusd_all/`: not present in the remote listing; files are exposed flat at dataset root.
- Full backtest readiness: not yet established. The manifest contains monthly M1 Bid/Ask files, tar archives, and auxiliary reports; the archive contents and required derived-timeframe availability still need to be inspected before declaring the dataset loader/backtest-ready.

Do not rerun the uploader or create another Kaggle dataset version to address these findings.
