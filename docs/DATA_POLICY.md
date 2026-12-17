# XAUUSD data policy

## Canonical instrument and source
- Instrument: XAUUSD (Gold vs US Dollar), not XAUUSDT.
- Primary source: Dukascopy via pinned `dukascopy-node@1.52.0`.
- Base timeframe: M1; Bid and Ask are requested separately.
- Time standard: UTC; source timestamps are Unix epoch milliseconds.
- `-fl` is enabled so flat/zero-volume M1 candles are not silently omitted.
- Session calendar follows Dukascopy's XAU/USD-specific Precious Metals schedule: Sunday 18:00 through Friday 17:00 `America/New_York`, with a weekday 17:00-18:00 maintenance break and an additional 13:00-17:00 closure on US national holidays. The IANA time zone database handles DST transitions automatically.
- Dukascopy is an OTC feed; it is not guaranteed to match the user's LiteFinance feed.

## One canonical working layout
All working raw files use exactly one path convention:

```text
data/raw/dukascopy/
  bid/xauusd-m1-bid-YYYY-MM-DD-YYYY-MM-DD.csv
  ask/xauusd-m1-ask-YYYY-MM-DD-YYYY-MM-DD.csv
  .cache/
  .tmp/
  .quarantine/
data/processed/
reports/data_quality/
logs/
```

`data/raw/dukascopy/`, `data/processed/`, cache, quarantine and logs are local/runner working data and are Git-ignored. The separate `data/xauusd/` directory in the Git tree contains only small documentation, status files and indexes; it is not a second raw-data destination.

## Durable remote storage
- Each calendar month is stored as one compressed bundle attached to a GitHub Release.
- The bundle contains exactly two raw M1 CSV files (Bid and Ask) plus `manifest.json`.
- The manifest records file names, byte sizes, row counts, UTC bounds, SHA-256 hashes, Bid/Ask timestamp overlap and close-spread statistics.
- Release tag convention: `xauusd-data-YYYY-MM-FROM-TO-v1`; asset: `xauusd-YYYY-MM.tar.gz`.
- GitHub Actions artifacts are temporary hand-off/debug outputs only. They are never the canonical archive.
- Raw CSVs are not committed to Git history. This avoids repository bloat and Git-history duplication.

## Resume and no-redownload rules
1. Before any network extraction, the workflow checks whether the exact month/range Release already exists.
2. If it exists, the asset is downloaded inside the GitHub runner, verified against its manifest and SHA-256 hashes, and restored byte-for-byte. The Dukascopy downloader is not called.
3. If the Release exists but the asset is absent, malformed or fails verification, the workflow stops. It does not silently overwrite or re-download.
4. Only when the exact Release does not exist does the workflow request that month from Dukascopy.
5. A new archive is published only after both sides pass full-file validation and packaging checks.
6. If an invalid local raw file already exists, the downloader preserves a byte-identical copy in `.quarantine/` before atomically replacing the working path with a validated file.

## Validation gates
A monthly CSV is not accepted merely because it has a header and one row. Validation checks:
- minimum row floor scaled to the requested fraction of the month (10,000 rows for a full month);
- at least 99.5% coverage of the DST-aware expected XAUUSD tradable-session minutes and no missing expected-session run longer than 10 minutes;
- these two temporal limits are enforced by `scripts/download_xauusd.py` before a downloaded or reused monthly CSV is accepted; a valid non-empty response with insufficient coverage or an overlong in-session gap is rejected;
- the current historical session model is not certified before 2011-04-10 (the modeled live-session guard); files requested before that date remain temporally UNVERIFIED/BLOCKED and must not be certified using the later-session model by extrapolation;
- Dukascopy-node extraction explicitly enables `--retry-on-empty`; this retries empty responses but does not replace temporal validation of partial non-empty responses;
- non-flat or positive-volume observations outside the modeled tradable session must be covered by a documented provider/holiday closure or exact documented close-boundary rule; unclassified out-of-session observations block acceptance; zero-volume flat candles remain preserved under the separate flat-candle rule;
- zero-volume flat candles outside the modeled tradable session are retained because `-fl` explicitly requests Dukascopy flat candles; every such row must have exactly zero volume and identical Open/High/Low/Close values. Non-flat/positive-volume prints outside the session are preserved in raw bundles only when their full M1 interval is inside a documented Dukascopy/provider or modeled holiday closure, or they are an exact documented close-boundary minute. These rows are counted in the manifest and excluded from research bars. Any out-of-session print not covered by a documented closure/boundary blocks the monthly Release;
- parseable, strictly increasing, unique UTC timestamps within the requested date range;
- numeric, finite, positive OHLC values, valid high/low geometry, and numeric finite non-negative volume;
- Bid/Ask timestamp overlap of at least 99.99% (small unmatched rows are reported and never filled) and no negative Ask-minus-Bid close spread;
- file size, row count and SHA-256 recorded in the manifest.

The independent archive audit additionally checks duplicates, malformed rows, Bid/Ask alignment and DST-aware XAUUSD session gaps. Unclassified in-session gaps remain blockers for certification; they are not filled or invented.

## Date-window rules
- Start is inclusive; end is exclusive.
- The first month may be partial only at the fixed source boundary 2003-05-05.
- Any other start date must be the first day of a month; this keeps each month tag canonical and prevents overlapping range variants from triggering a duplicate full-month download.
- Every month thereafter is a calendar-month window.
- End must be the first day of a month so the final requested month is complete.
- A zero-row response is not proof of a legitimate no-data month. It is recorded and fails strict extraction until independently reviewed.

## Rebuild and research
- Restore verified monthly Releases with `scripts/restore_xauusd_release_range.py`.
- Build M1/M5/M15/H1/H4/D1/W1 Parquet from raw M1 using `scripts/download_xauusd.py --no-download`.
- Never forward-fill missing prices or synthesize candles.
- Preserve Bid and Ask separately; execution-side pricing and spread are modeled later without double-counting.
- The backtest loader filters every M1 timestamp outside the DST-aware expected tradable-session calendar. Raw bundle bytes remain unchanged; documented closure prints stay available for audit but cannot influence indicators, signals, entries or exits.
- No strategy backtest is certified until data coverage, gap classification, Bid/Ask integrity and resampling have passed review.


## Unified ten-year + recovery archive
- Canonical research bundle path: `data/archive/xauusd/monthly/xauusd-YYYY-MM.tar.gz`.
- The 120-month range 2016-12..2026-11 is stored as exactly 120 monthly bundles in one archive directory.
- The recovered 21-month range 2025-03..2026-11 is nested in those 120 months; it is not maintained as a second permanent archive or separate Kaggle dataset.
- During migration only, recovery and ten-year source directories may be staged separately. After checksum and full OHLCV overlap verification, one bundle per month is copied into the canonical archive. Backtests read only the canonical archive.
- GitHub Releases remain the monthly durable object store. Kaggle mirrors the same 120 monthly bundles in one dataset/version. Reports record the canonical bundle hashes.
