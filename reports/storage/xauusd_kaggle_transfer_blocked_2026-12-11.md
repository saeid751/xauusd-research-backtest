# XAUUSD → Kaggle transfer: blocked at credential step

Date: 2026-12-11 (UTC)
Branch: `research/combined-10y-21m-backtest-2026-12-10` (HEAD `8bdbfb4`, fast-forwarded before checks)
Dataset: `kbpl751/xauusd-historical-archive-20261210` (private, unchanged)
Remote prefix: `xauusd_all/`

## Result

| Step | Result |
|---|---|
| 1. Branch sync + read `scripts/kaggle_rest_upload.py`, `docs/KAGGLE_REST_FLAT_UPLOAD.md` | DONE |
| 2. Source inventory (697 files, 1,254,594,690 bytes, SHA-256 each) | DONE |
| 3. Completeness vs manifest and QC records | DONE, PASS |
| 4. Dry run `--source-dir data/output/xauusd_all` | DONE, exit 0, no upload |
| 5. Real transfer `--execute` | BLOCKED (no credentials) |
| 6. Credential handling | Names only; no value printed |
| 7. Flat `xauusd_all/` layout | Not created (no upload) |
| 8. Destination listing + SHA-256 comparison | Not run (no upload) |
| 9. JSON report | `reports/storage/xauusd_kaggle_transfer_precheck.json` |

## Exact failing step and error

Stage: `scripts/kaggle_rest_upload.py` → `transfer_directory()` → `KaggleRestClient.from_environment()` → `KaggleRestClient.__init__`.

```
ValueError: Kaggle API key/token is missing
```

No network write was attempted. The dataset stayed at its previous version (6 old files under `xauusd/`, none under `xauusd_all/`).

Missing environment variable names: `KAGGLE_KEY` or `KAGGLE_API_TOKEN`. A legacy key also needs `KAGGLE_USERNAME`. `~/.kaggle/kaggle.json` is absent.

## Source verification that did pass

- Flat layout: no subdirectory, no symlink, no zero-byte file.
- Fresh SHA-256 of 695 data files equals the values in `file_hashes.json`.
- Two files differ from `file_hashes.json` by design: `file_hashes.json` (a file cannot record its own hash) and `final_report.md` (rewritten after the hashes were written).
- Manifest: 283 full months, 2003-05 → 2026-11, no duplicate month, every listed file present, size and SHA-256 match, QC = PASS for all 283.
- Dec 2026 stays PARTIAL and outside the full-month count:
  `XAUUSD_2026-12_M1_BID_PARTIAL.csv` (713,815 bytes) and `XAUUSD_2026-12_M1_ASK_PARTIAL.csv` (713,002 bytes).
- Derived timeframes in `data/processed/xauusd_timeframes/`: 3396 files, 550,687,553 bytes, all SHA-256 equal to `reports/validation/timeframe_outputs.csv`.
- Those 3396 timeframe files are not inside `data/output/xauusd_all/`, so the current uploader would send only the 697 flat-directory files.

## Kaggle side, read-only check

- Listing shows only the 6 older probe/metadata objects under `xauusd/`.
- No object under `xauusd_all/` exists yet.

## Flat staging folder (2026-12-11, later step)

`scripts/stage_xauusd_kaggle_transfer.py` built one flat folder that holds the M1 archive and the derived timeframes together.

| Item | Value |
|---|---|
| Staging folder | `data/output/xauusd_kaggle_stage/` |
| M1/manifest/QC files | 697 |
| Timeframe files | 3396 |
| Files in folder (with `transfer_inventory.json`) | 4094 |
| Total bytes of the 4093 data files | 1,805,282,243 |
| Name collisions between the two groups | 0 |
| Independent re-hash of the 4093 data files | all equal, 0 mismatch, 0 missing, 0 extra |
| Nested folders / zero-byte files | 0 / 0 |

Dry run on the staging folder reports 4094 files and 1,805,857,122 bytes (the inventory file adds 574,879 bytes). `--execute` on the staging folder stops at the same credential error below.

The staging folder is a copy. The source folders were not moved, rewritten or deleted.

## What is needed to finish

Set `KAGGLE_KEY` (Kaggle API token, commonly starts with `KGAT_`) or a legacy `KAGGLE_KEY` + `KAGGLE_USERNAME`, as a project secret that reaches the shell. Then run:

```bash
python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

Nothing else was changed: no re-extraction, no download, no paid service, no source rewrite, no visibility change, no `main` change, no PR merge.
