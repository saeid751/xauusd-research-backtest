# XAUUSD flat archive → Kaggle pipeline

The orchestration entry point is `scripts/kaggle_archive_pipeline.py`.

## Ordered execution

1. Strictly audit the existing flat archive. It must contain exactly 120 ten-year bundles and 21 recovery bundles, all QC-passed, with all 21 Bid/Ask overlap months identical.
2. Run the existing 10-year, 21-month and combined-union baseline backtests. The 21-month source is not treated as 21 months unless every calendar month is present.
3. Publish a new version of the existing private Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`.
4. Verify that every local upload file appears in Kaggle with the same filename and byte count.
5. Only after stages 1–4 succeed, extract the earlier history from Dukascopy, reusing valid local monthly M1 files and downloading only missing months. Package each month into the same flat directory as `xauusd-YYYY-MM-history.tgz`.
6. Publish a second Kaggle version and verify names and byte counts again.

No source archive is synthesized. Invalid/short sample CSVs do not satisfy the 141-bundle gate. Existing history bundles are verified and reused; they are not overwritten. The pipeline does not delete old Kaggle files, change dataset visibility, or touch the GitHub main branch.

## Run

From the repository root, with the flat archive already staged:

```bash
python scripts/kaggle_archive_pipeline.py
```

To publish only the verified 10-year + 21-month source set, without starting the earlier-history extraction:

```bash
python scripts/kaggle_archive_pipeline.py --skip-history
```

Default earlier-history interval: `2003-05-05` inclusive through `2016-12-01` exclusive. The existing downloader's strict monthly checks apply; a failed/no-data month blocks the history publication rather than being silently omitted.

## Runtime prerequisites

- Python dependencies already listed in `requirements.txt`.
- Node.js/npm/npx and `dukascopy-node@1.52.0` for the historical extraction stage.
- Kaggle CLI installed and authenticated. A current `KGAT_` token is passed via `KAGGLE_API_TOKEN`; a legacy key requires `KAGGLE_USERNAME` + `KAGGLE_KEY`.
- Kaggle credentials are never printed.

The script intentionally does not install software or create credentials. If the Kaggle CLI or Node/npm is unavailable, it stops with an explicit prerequisite error. Kaggle post-upload verification checks file names and byte counts; the local pre-upload audit verifies each archive's embedded manifest and Bid/Ask content. A full byte-for-byte remote re-download is not performed.
