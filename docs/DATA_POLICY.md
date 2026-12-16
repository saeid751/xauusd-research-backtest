# XAUUSD data policy

## Canonical instrument and source
- Instrument: XAUUSD (Gold vs US Dollar), not XAUUSDT.
- Primary source: Dukascopy via pinned `dukascopy-node@1.52.0`.
- Base timeframe: M1; Bid and Ask are requested separately.
- Time standard: UTC; source timestamps are Unix epoch milliseconds.
- `-fl` is enabled to include zero-volume flat candles. It does not guarantee one output row for every scheduled-open minute. A missing expected-session timestamp is therefore an unclassified observation, not proof of provider data loss or a harmless no-tick minute. Record it in the gap audit; do not synthesize or forward-fill it.
- For the live-product regime, the working regular-hours model follows Dukascopy's XAU/USD Precious Metals schedule: Sunday 18:00 through Friday 17:00 `America/New_York`, with a weekday 17:00-18:00 maintenance break and automatic DST handling. Dukascopy's official trading-hours page specifies that XAU/USD is not tradable from 17:00-21:00 GMT in summer / 18:00-22:00 GMT in winter on US national holidays. The corresponding 13:00-17:00 New York holiday closure is applied only outside exact provider-calendar coverage, using the major US market-holiday set (not all federal holidays; Columbus Day and Veterans Day are excluded). Exact provider entries supersede this fallback. Good Friday is not assumed closed without a dated provider entry. Dukascopy's company-news archive dates the Gold live-account launch to 2011-04-08. To avoid assuming an intraday launch time, the model starts only at the first full scheduled session after that date: 2011-04-10 22:00 UTC. Dukascopy's Q2 2015 report also publishes an XAU/USD weekly chart spanning 2008-2015, so historical prices existed before the live-account launch; however, that chart does not establish M1 feed provenance or the historical intraday session regime. The 2003-2011 M1 archive therefore remains UNVERIFIED for session/provenance purposes.
- Dukascopy is an OTC feed; it is not guaranteed to match the user's LiteFinance feed.

## Local extraction staging layout
The downloader's temporary/local runner staging path is:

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

`data/raw/dukascopy/`, `data/processed/`, cache, quarantine and logs are transient local/runner staging only and are Git-ignored. The only committed candle-history directory is `data/output/xauusd_all/`. `data/calendar/` contains session-calendar configuration, not candles. Documentation and QA evidence belong under `docs/` and `reports/`; do not create another durable candle-data directory.

## Current durable historical archive
- The current unified historical M1 source on the research branch is `data/output/xauusd_all/`.
- It is a single flat directory containing 566 monthly M1 BID/ASK CSVs for 283 calendar months (2003-05 through 2026-11), plus archive indexes/diagnostics and retained compressed source artifacts.
- The 120-month range and the 21-month recovery range are views into this same archive; they must not be stored or backtested as separate datasets.
- Do not use the retired `data/archive/xauusd/monthly/` path. It was removed because it contained placeholders, not a valid canonical archive.
- Preserve source M1 files byte-for-byte. Derive research timeframes from this one M1 source and record source/output hashes and coverage in reports.
- Any GitHub Release or Kaggle mirror is a secondary copy only; it must mirror the same source files and be hash-verified before it is treated as available.
- The canonical flat directory currently inventories 697 files (566 completed-month M1 BID/ASK CSVs for 283 months, two explicitly partial December 2026 M1 files, archive bundles, and manifests/QA indexes). The completed source window is 2003-05 through 2026-11; partial December data is excluded from full-month research windows.
- Derived M5/M15/H1/H4/D1/W1/MN1 BID and ASK Parquet files must be built from the canonical M1 source and written flat into `data/output/xauusd_all/`. The 120-month and 21-month research windows are filters over the same full-history source, not separate archives.

## Resume and no-redownload rules
1. Before any network extraction, the workflow checks whether the exact month/range Release already exists.
2. If it exists, the asset is downloaded inside the GitHub runner, verified against its manifest and SHA-256 hashes, and restored byte-for-byte. The Dukascopy downloader is not called.
3. If the Release exists but the asset is absent, malformed or fails verification, the workflow stops. It does not silently overwrite or re-download.
4. Only when the exact Release does not exist does the workflow request that month from Dukascopy.
5. A new archive is published only after both sides pass full-file validation and packaging checks.
6. If an invalid canonical raw file already exists, the downloader preserves it in place and returns a no-clobber conflict. It never moves, deletes, or replaces canonical raw bytes; recovery must use a separately reviewed candidate and an explicit archival procedure.

## Validation gates
A monthly CSV is not accepted merely because it has a header and one row. Validation checks:
- minimum row floor scaled to the requested fraction of the month (10,000 rows for a full month);
- expected-session coverage and contiguous missing runs are measured and recorded as diagnostics. They are not by themselves a download-rejection rule because `-fl` does not guarantee a row for every scheduled-open minute. The independent full-archive audit must classify every gap using instrument-specific calendar evidence or independent source/tick evidence; unclassified gaps block backtest certification;
- zero-volume non-flat OHLC is not automatically malformed. Preserve the raw volume value, validate OHLC geometry independently, and record `UNRESOLVED_VOLUME_SEMANTICS`. Price-only research may use geometrically valid OHLC only after time-gap certification; volume-dependent research must exclude/flag these rows. Do not synthesize volume or flatten OHLC. Monthly raw bundles may be integrity-valid while explicitly marked ineligible for research; bundle integrity is separate from price-only and volume-dependent eligibility. Zero-volume flat candles outside the live-product session are retained. Non-flat/positive-volume prints outside the session are preserved only when covered by a dated provider closure or exact provider break-boundary rule; generic holiday proxies do not authorize them. Any unexplained out-of-session print blocks research eligibility;
- parseable, strictly increasing, unique UTC timestamps within the requested date range;
- numeric, finite, positive OHLC values, valid high/low geometry, and numeric finite non-negative volume;
- exact Bid/Ask timestamp parity for every accepted monthly bundle and strict archive certification (zero BID-only and zero ASK-only timestamps); no timestamps are inserted or forward-filled; no negative Ask-minus-Bid close spread;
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
- The historical source for this project is the existing flat `data/output/xauusd_all/` archive. Do not re-download it or assume it is present in a different runner path.
- Build the durable flat archive's derived M5/M15/H1/H4/D1/W1/MN1 outputs with `scripts/build_xauusd_timeframes_flat.py`; it reads one month at a time directly from `data/output/xauusd_all/` and writes all timeframe outputs into the same flat directory. MN1 is UTC calendar-month anchored (`MS`); W1 is Monday-anchored and stitched across month boundaries. The older `scripts/download_xauusd.py::resample_side` remains a local extraction/staging helper and is not the memory-bounded full-archive builder.
- Never forward-fill missing prices or synthesize candles.
- Preserve Bid and Ask separately; execution-side pricing and spread are modeled later without double-counting.
- The backtest loader uses the documented live-product session regime from the first full session after the 2011-04-08 launch date (2011-04-10 22:00 UTC) onward. Pre-launch MTF bars are explicitly marked `UNVERIFIED_PRE_LAUNCH`, never marked complete, and excluded by `load_complete_bars`; legacy Parquet files without the session-status field must be rebuilt before loading. Raw bundle bytes remain unchanged.
- No strategy backtest is certified until data coverage, gap classification, Bid/Ask integrity and resampling have passed review. The official US-national-holiday rule is part of the XAU/USD schedule; Good Friday is not assumed closed without a dated provider entry.


## Combined research windows
- The 120-month range and the 21-month recovery range are date-filtered views of the single `data/output/xauusd_all/` history.
- Never concatenate both windows as independent inputs; their overlapping months would be double-counted.
- The older tarball-based `scripts/backtest_xauusd_archive_union.py` workflow and retired `data/archive/xauusd/monthly/` path are not the current flat-M1 archive interface.


## Flat multi-timeframe build
For the current flat M1 source in `data/output/xauusd_all/`, use `scripts/build_xauusd_timeframes_flat.py` rather than the older full-side in-memory resampler. It reads one monthly CSV at a time, writes M5/M15/H1/H4/D1/W1/MN1 BID and ASK Parquet outputs flat into the selected output directory, stitches W1 across month boundaries, and writes SHA-256/coverage metadata. See `docs/TIMEFRAME_BUILD_GUIDE.md`. Full archive processing requires the existing 566 completed-month M1 BID/ASK CSVs (1,141,732,660 bytes) to be staged in an execution environment; never re-download them from Dukascopy.


## Volume semantics and validator modes

- A zero-volume candle with non-flat but geometrically valid OHLC is retained unchanged and reported as a **volume-semantics warning**, not a price-integrity failure.
- Price-only research may use its OHLC only after the relevant session-gap and Bid/Ask gates pass. Volume-dependent research must exclude these rows.
- `scripts/validate_existing_data.py --strict` applies the price-only default: these rows produce `PASS_WITH_VOLUME_WARNINGS` when no other blockers exist.
- Add `--volume-dependent` to make zero-volume non-flat candles certification blockers. Invalid/non-finite/negative volume, invalid OHLC geometry, duplicate timestamps, Bid/Ask mismatches and unclassified in-session gaps remain blockers in either mode.
- No volume is synthesized, forward-filled or edited.
