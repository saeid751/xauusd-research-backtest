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

## Archive coverage and contents

The downloaded `manifest.json` records 283 complete M1 months from 2003-05 through 2026-11: 163 historical months (2003-05..2016-11) plus 120 main months (2016-12..2026-11). The 21-month period 2025-03..2026-11 is explicitly a subset of those 120 months, not an additional range. December 2026 is separate and partial. The downloaded `qc_report.json` reports 283 complete BID files, 283 complete ASK files, 10,364,649 BID rows, 10,364,649 ASK rows, and status summary `ALL PASS` for that complete-month archive. December's two partial artifacts are separate and must not be conflated with that PASS result. `dec_2026_partial.json` explicitly reports `status: FAIL`: 12,581 BID rows through 2026-12-10 19:45 UTC, 12,586 ASK rows through 19:46 UTC, zero BID-only timestamps, and five ASK-only timestamps. The partial month therefore remains quarantined unless a downstream loader deliberately inner-joins Bid/Ask timestamps and records the five excluded ASK-only rows; its common timestamp ceiling is 19:45 UTC.

The 121 monthly `.tar.gz` bundles cover 2016-12 through 2026-12. A downloaded 2016-12 bundle contained three members: BID M1 CSV, ASK M1 CSV, and its own manifest. A downloaded December 2026 bundle likewise contained BID/ASK M1 CSVs and a manifest, with its partial cutoff recorded in the member names. These are packaged M1 archives, not evidence of M5/M15/H1/H4/D1/W1 files. No derived timeframe CSVs were found in the transfer manifest; they must be built from the M1 source before multi-timeframe backtesting.

## SHA-256 spot checks

These remote downloads matched both the manifest byte size and SHA-256:

- `xauusd-2016-12.tar.gz`, served remotely as `xauusd-2016-12.tar.gz.bin`: 894,191 bytes; SHA-256 matched.
- `XAUUSD_2003-05_M1_ASK.csv`: 1,373,516 bytes; SHA-256 matched.
- `XAUUSD_2003-05_M1_BID.csv`: 1,373,911 bytes; SHA-256 matched.

These were the initial spot checks. A later private Kaggle CPU notebook run (version 4, 2026-12-11) streamed and SHA-256 hashed all 697 mounted data files in 8 MiB chunks. It processed 1,254,594,690 bytes in 41.439 seconds; all 697 hashes matched the transfer manifest. No bulk archive download to Deepnote was performed. See `reports/storage/kaggle_full_sha256_verification_2026-12-11.json` for the machine-readable result.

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

The local `--verify-hashes` mode still downloads approximately 1.25 GB and must not be run without explicit approval. The full verification already completed in the private Kaggle notebook against the mounted dataset, so rerunning the local download-based mode is unnecessary. A Kaggle HTTP 429 stops the verifier; it does not hammer the API with automatic retries.

## Current status

- Remote inventory and byte-size reconciliation: verified.
- SHA-256 for the three initial samples: verified.
- Full SHA-256: **PASS — 697/697 files, 1,254,594,690 bytes, zero mismatches** (Kaggle notebook version 4, 2026-12-11).
- Physical folder prefix `xauusd_all/`: not present in the remote listing; files are exposed flat at dataset root.
- Full backtest readiness: not yet established. The manifest contains monthly M1 Bid/Ask files, tar archives, and auxiliary reports; the archive contents and required derived-timeframe availability still need to be inspected before declaring the dataset loader/backtest-ready.

Do not rerun the uploader or create another Kaggle dataset version to address these findings.
