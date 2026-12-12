# One canonical XAUUSD archive (10-year + recovered 21-month data)

## Single source of truth
All accepted monthly Bid/Ask bundles belong in exactly one durable archive:
`data/archive/xauusd/monthly/xauusd-YYYY-MM.tar.gz`.

The final archive contains exactly 120 calendar-month bundles for 2016-12 through 2026-11. The recovered 21-month range (2025-03 through 2026-11) is nested within those 120 months and is stored once, not as a second archive. The other 99 months come from the ten-year extraction/recovery source.

Temporary staging/source directories may remain separate during verification. They are inputs only; backtests and durable downstream exports read the canonical archive only.

## Build and backtest
```bash
python scripts/backtest_xauusd_archive_union.py \
  --ten-year-source-bundles /path/to/verified-120-month-source \
  --recovery-21m-source-bundles /path/to/verified-21-month-source \
  --canonical-archive-dir data/archive/xauusd/monthly \
  --output-dir reports/backtests
```

Before copying, every source bundle is verified. The 21 overlapping months are compared Bid and Ask timestamp-by-timestamp and OHLCV-by-OHLCV. Any mismatch aborts. Existing canonical files are never overwritten: an identical hash is idempotently accepted; a different hash is a hard failure. Exactly 120 monthly bundles must exist after assembly.

All three backtests (10-year, 21-month slice, and combined full 10-year union) read the same canonical directory. The 21-month slice is a filtered view of that archive, not a second copy.

## Remote storage
GitHub Releases remain the durable monthly object store (one immutable asset per month), while the repository contains scripts, manifests/indexes, reports, and provenance. Kaggle should mirror the same 120 monthly assets into one dataset/version. Do not create a separate Kaggle dataset for the 21-month subset. Verify SHA-256 after upload.

## Safety
This script performs no download, upload, deletion, or source modification. It creates the canonical archive folder only after source QC and overlap equality are established. Never merge into main without approval.
