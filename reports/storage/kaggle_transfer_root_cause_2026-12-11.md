# Kaggle transfer root-cause audit — 2026-12-11

## Decision

**Transfer is blocked by data/credential co-location, not by an invalid Kaggle token.** The token works in the connected Deepnote project. The reported full archive is in Freebuff, but that runtime has previously reported no Kaggle credential environment variables. Deepnote has credentials but no archive. The Kaggle dataset currently contains only six small probe/metadata files.

## Directly verified live evidence

### Deepnote source and credentials

Project: `e76277dc-32f9-47d4-9b37-8b58ba50c077`  
Notebook: `0c781546d1af4f098456f3ef6db2af61`

Fresh runtime checks:
- `KAGGLE_USERNAME`: SET
- `KAGGLE_KEY`: SET
- Current token format: `KGAT_` (value never printed)
- Bearer authentication to Kaggle: HTTP 200
- Kaggle REST client: PASS
- Read-only remote list/download: PASS

Run IDs:
- `c4bf4331-3fee-456f-ba2f-902c0ff1c96c` — REST client auth and 6-file list.
- `719cb9f9-2f89-4683-bb6a-f7cc226676ae` — fresh bearer auth, source path checks, manifest/status/CSV downloads.
- `2cb5c32b-3289-4d51-9fae-16ca2c5b5307` — audit and December manifest reads.

The Deepnote project has no source archive at:
- `data/output/xauusd_all/`
- `data/archive/xauusd/monthly/`
- `data/raw/dukascopy/`

The Kaggle CLI and Kaggle Python package are not installed there, but this is not a blocker: `requests` is installed and the requests-only uploader authenticates successfully. No installation is needed.

### Live Kaggle dataset contents

Dataset: `kbpl751/xauusd-historical-archive-20261210`

Exactly six files were listed, no next page:
| Remote file | Bytes |
|---|---:|
| `xauusd/2025/01/STATUS.json` | 1,355 |
| `xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv` | 977 |
| `xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv` | 977 |
| `xauusd/2026-12/manifest.json` | 682 |
| `xauusd/AUDIT_CONSISTENCY.md` | 1,535 |
| `xauusd/manifest.csv` | 4,135 |

The two January CSVs have the same SHA256 `4201bfc51a75ca8011b42a1d9778bfe02b654e1dd2b2e753ee1c4ee30a5746c2`, are each 977 bytes and contain 20 data rows. The remote `STATUS.json` explicitly says `INVALID_SAMPLE_DO_NOT_USE`; the files must not be used for research/backtesting.

The 4,135-byte `manifest.csv` contains 9 metadata rows (2026-03 through 2026-11), with M1/M5 row counts and checksums; it does not include those month candle files. The audit metadata says M1/M5 row counts reconcile for those nine months and M5 OHLC mismatch is zero. This is metadata consistency, not presence of the source data. The December manifest describes BID only, M1/M5, from 2026-12-01 through 2026-12-04 (5,638 M1 and 1,126 M5 rows). It is not a complete December Bid/Ask archive.

No Kaggle write, version creation or dataset mutation was performed during this audit.

## Freebuff-reported source archive

The latest Freebuff output supplied by the user reports:
- `data/output/xauusd_all/` flat root, 0 subdirectories.
- 697 files / 1,254,594,690 bytes (~1.17 GiB).
- 568 CSVs: 283 BID + 283 ASK complete-month CSVs, plus two December PARTIAL CSVs.
- 129 additional tarballs/manifests/QC/hash/report files.
- 283 months from 2003-05 through 2026-11; 283 QC PASS.
- 10,364,649 BID and 10,364,649 ASK rows.
- Fresh CSV SHA256 reportedly reconciled with 0 mismatches.

These are user-supplied Freebuff reports; the Freebuff filesystem is not exposed to this connected session, so these local claims were not independently recalculated.

Prior Freebuff execution reports repeatedly showed the Kaggle variables absent from that Freebuff runtime. This conflicts with Deepnote, where the variables are present and the token passes the live API check. The user has already supplied the credentials multiple times; do not ask them to resend. The remaining credential defect is the secret-to-process/runtime binding in Freebuff, not the credential itself.

## Timeframe validation status

The Freebuff report states M5/M15/H1/H4/D1/W1 were generated, but the recorded validation only covered five representative files. It does not establish all-283-month validation for all six derived timeframes. The parser now skips unparseable rows, but the exact skipped-row count and file/timestamp list are still absent.

Therefore:
- M1 archive structure/hash/loader: reported PASS, not independently reproduced here.
- M5/M15/H1/H4/D1/W1 generation: reported complete.
- All-month validation for those six timeframes: NOT COMPLETE / NOT EVIDENCED.
- Parser skipped-row audit: NOT COMPLETE / NOT EVIDENCED.
- Full six-timeframe backtest readiness: NOT CERTIFIED.

## Why previous transfer attempts did not complete

1. The legacy `scripts/kaggle_archive_pipeline.py` expects 141 monthly `.tar.gz` bundles in `data/archive/xauusd/monthly/`, and requires the Kaggle CLI. The current handoff is a 697-file flat directory `data/output/xauusd_all/`; that legacy pipeline is the wrong interface and wrong source path.
2. The newer `scripts/kaggle_rest_upload.py` is the correct path. It uses `requests`, supports `KAGGLE_KEY`/`KAGGLE_API_TOKEN`, and has passed authentication and unit tests. It cannot upload files that are not in its local source directory.
3. Deepnote has working credentials but no archive. Freebuff has the archive according to the user's reports, but its process previously did not see the credentials. The two prerequisites are separated across runtimes.
4. The current Kaggle dataset's six files are probe/metadata, not the 283-month archive. No actual bulk upload has occurred.

## Resolution path

The single remaining transfer prerequisite is to make the existing Freebuff source folder and a working Kaggle credential available to the same runtime. Freebuff should inspect the secret-to-runtime binding and confirm the environment variables without printing values. Once the API check returns HTTP 200, run:

```bash
python3 scripts/kaggle_rest_upload.py --source-dir data/output/xauusd_all --execute
```

Keep full remote SHA256 verification enabled. Do not re-extract/re-download data, do not delete old Kaggle versions, and do not switch datasets.

After transfer, compare every remote path, byte size and full SHA256 with the local manifest; then load the remote archive and run a deterministic smoke backtest. Separately, complete memory-bounded all-month validation of M5/M15/H1/H4/D1/W1 and report the exact parser skipped-row count before final certification.

## Safety and change control

No market data was downloaded from Dukascopy, deleted, overwritten or re-extracted. No Kaggle dataset version was created. No paid service, billing change, public visibility change, remote deletion, `main` modification or PR merge occurred.
