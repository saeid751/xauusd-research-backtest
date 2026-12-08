# XAUUSD data index and recovery notes

## Raw-data location
The one canonical working location for raw files is `data/raw/dukascopy/{bid,ask}/`. These large CSVs are not committed to Git history.

The durable remote archive is stored as one verified bundle per month in GitHub Releases:
- Tag: `xauusd-data-YYYY-MM-FROM-TO-v1`
- Asset: `xauusd-YYYY-MM.tar.gz`
- Bundle contents: Bid CSV, Ask CSV and `manifest.json` with row counts, UTC bounds, byte sizes, SHA-256 checksums and Bid/Ask spread checks.

GitHub Actions artifacts are temporary and are not the canonical archive. Existing Releases are verified and reused before any new extraction; an invalid existing Release causes a fail-closed stop rather than an automatic re-download.

## January 2025 warning
The Git-tree files under `data/xauusd/2025/01/` are only 977-byte samples with 20 data rows each and identical Git blob hashes. They are not the full January 2025 archive and must not be used for research or backtesting. Their audit status is `INVALID_SAMPLE_DO_NOT_USE`.

## Restoring a range
Use `scripts/restore_xauusd_release_range.py --start YYYY-MM-DD --end YYYY-MM-01` to restore previously archived months into the canonical raw-data path. The script verifies the monthly bundle and refuses to overwrite a different existing raw file.

See `docs/DATA_POLICY.md` and `docs/FREEBUFF_EXECUTION.md` for the full storage and extraction policy.
