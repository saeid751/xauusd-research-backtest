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

## The two repaired months

- **2026-07**: last bar `2026-07-31T20:59:00Z` (Friday), month cap `2026-08-01T00:00:00Z`
  (Saturday) -> 180 min of weekend closure. Audit `UNEXPECTED = 180`; now `unexpected = 0`.
- **2026-10**: last bar `2026-10-30T20:59:00Z` (Friday), month cap `2026-11-01T00:00:00Z`
  (Sunday) -> 1,620 min (27 h) of weekend closure. Audit `UNEXPECTED = 1620`; now `unexpected = 0`.

Neither is missing data, so no re-download was needed. The repair is: generate the missing
per-month manifests, reclassify the trailing weekend closure, and re-validate.

July M5 note: raw M5 has `2026-07-03T16:55:00Z` (a 4-bar partial bucket) that clean M5 drops;
hence 6,275 = (31,379 - 4) / 5.

## Next cycle

Recovered data ends `2026-11-30`. Calendar year 2027 has not started (2026-12-05), so all 12
months are `PENDING_NO_DATA` in [`2027-plan.json`](2027-plan.json). The immediate next month,
2026-12, was extracted with `scripts/monthly_extract.py`: M1 = 5,638 rows, M5 = 1,126 rows,
`2026-12-01T00:00Z` .. `2026-12-04T21:59Z`, 0 duplicates, 0 OHLC violations, resume verified.

## Committed raw month: 2026-03 (bid + ask)

March 2026 was extracted fresh from Dukascopy (bid and ask, M1) and committed under the
standard layout [`2026/03/`](2026/03/): 38,220 rows per side, `2026-03-01T00:00Z` ..
`2026-03-31T23:59Z`, 0 duplicates, 0 OHLC violations, 0 unexpected gap minutes, 0 negative
spreads. The bid file's SHA-256 (`bc499555…9821b`) is identical to the `raw_m1_sha256` for
2026-03 in `manifest.csv`, so the original recovered data is reproduced exactly.
Details: [`2026/03/manifest.json`](2026/03/manifest.json) and
[`reports/data_quality/xauusd_2026-03_qc.md`](../../reports/data_quality/xauusd_2026-03_qc.md).
