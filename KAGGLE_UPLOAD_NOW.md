# XAUUSD → Kaggle: one-file transfer instruction

**Use this file only.** Do not use any other Kaggle dataset or upload guide.

## Destination

- Kaggle dataset: `kbpl751/xauusd-historical-archive-20261210`
- Remote folder: `xauusd_all/`
- Source folder: `data/output/xauusd_all/` (the existing Freebuff archive)
- Keep the folder flat. Do not re-extract, re-download, rename, or delete source files.

## Current blocker (verified 2026-12-11)

The archive and Kaggle credentials are in different execution environments:

- Freebuff has the existing archive at `data/output/xauusd_all/`, but its latest reported environment had no `KAGGLE_USERNAME`, `KAGGLE_KEY`, or `KAGGLE_API_TOKEN`.
- The connected Deepnote project has a Kaggle environment integration, but its current recursive file inventory has **no** `xauusd_all/`, CSV, ZIP, or TAR archive files.
- This ChatGPT session has no Freebuff shell or file-transfer connector. Therefore it cannot start the authenticated upload from Freebuff, and Deepnote cannot upload files it does not possess.

**Do not run the uploader in Deepnote until the existing archive bytes have been copied there. Do not re-download market data.**

## Exact upload command

Run this in the environment that contains the complete source folder **and** has Kaggle credentials configured as secure environment variables:

```bash
python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

The script's default destination is already the single destination above. It uploads all non-empty files in the flat source folder under `xauusd_all/`, creates a Kaggle dataset version, then checks remote names, sizes and SHA-256 readback. Do not use `--skip-remote-hash`.

## Acceptance checks before calling the transfer complete

1. Confirm the source folder is flat and inventory every file.
2. Confirm the source includes the expected M1 archive, all intended M5/M15/H1/H4/D1/W1 outputs (or their documented packaged form), manifests, QC and hashes. Do not infer timeframe completeness from the M1 file count.
3. Record loader skipped-row count; require zero or list every quarantined exception.
4. Run the command above.
5. Require remote file names, byte sizes and full SHA-256 hashes to match the local transfer manifest.
6. Run a remote load and a small deterministic smoke backtest from the Kaggle copy.

## Status

**NOT UPLOADED.** No Kaggle write has been made. The remaining blocker is co-locating the already-existing archive with valid Kaggle credentials in one execution environment. No paid service, billing change, public visibility change, old-version deletion, or GitHub main merge is authorized.
