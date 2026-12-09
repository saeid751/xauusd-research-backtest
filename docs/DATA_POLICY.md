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
- The manifest records file names, byte sizes, row counts, UTC bounds, SHA-256 hashes, Bid/Ask timestamp overlap and close-spread statistics. New manifests also record `strict_research_eligible` and `research_readiness`; legacy manifests may predate this strict field.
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
- zero-volume flat candles outside the modeled tradable session are retained because `-fl` explicitly requests Dukascopy flat candles; every such row must have exactly zero volume and identical Open/High/Low/Close values. Non-flat or positive-volume out-of-session rows are retained unchanged in the raw archive and counted as session exceptions; they block research certification, not byte-preserving raw archival;
- parseable, strictly increasing, unique UTC timestamps within the requested date range;
- numeric, finite, positive OHLC values, valid high/low geometry, and numeric finite non-negative volume;
- Bid/Ask timestamp overlap of at least 99.99% (small unmatched rows are reported and never filled) and no negative Ask-minus-Bid close spread;
- file size, row count and SHA-256 recorded in the manifest.

The independent archive audit additionally checks duplicates, malformed rows, Bid/Ask alignment and DST-aware XAUUSD session gaps. Unclassified in-session gaps remain blockers for certification; they are not filled or invented.

**Raw archive QC and strict research readiness are separate gates.** A raw bundle can pass archival QC (including the 99.5% coverage floor) while still failing the stricter research gate if even one expected session minute is absent. New manifests therefore set `strict_research_eligible=true` only when both sides have zero missing expected-session minutes, zero non-flat/positive-volume out-of-session exceptions, exact timestamp alignment and non-negative spread; otherwise `research_readiness=REVIEW_REQUIRED`. Legacy releases without the strict field are treated as legacy metadata and must be checked against the separate readiness audit before use. In particular, the immutable June and July 2026 raw v1 Releases are archived and byte-verified, but their separate readiness audits record one missing expected minute on both sides: 2026-06-19 16:59 UTC and 2026-07-03 16:59 UTC, respectively. Independent one-day Dukascopy requests also omitted those minutes. Do not use June or July 2026 as strict research input until the session-calendar discrepancy is authoritatively resolved. September 2026 raw v1 contains 89 out-of-session non-flat/positive-volume exceptions per side; its separate session-only research Release is QC_PASSED and strictly research-eligible.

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
- No strategy backtest is certified until data coverage, gap classification, Bid/Ask integrity and resampling have passed review.

## Session-only research dataset (derived; raw remains immutable)
- Raw monthly Release assets are immutable source evidence. Do not edit or delete out-of-session source rows to make a raw archive pass QC.
- For strategy research, build a separate session-only dataset with `scripts/build_xauusd_research_session_dataset.py`. It retains only timestamps in the DST-aware Dukascopy XAUUSD expected-session calendar; this excludes weekend/maintenance flat placeholders and any non-flat/positive-volume rows recorded outside the modeled session.
- The builder requires complete expected-session minute coverage, valid OHLC/volume, exact Bid/Ask timestamp alignment, and no negative in-session Ask-minus-Bid spread. It never fills or synthesizes missing bars.
- The derived archive has its own manifest, checksums, and QC report. Its `research_eligible=true` applies only to the derived session-only dataset; it does not change the status or bytes of the raw source Release.
- If any expected session minute is missing, derivation fails and the month remains blocked pending separate investigation. Do not relax the calendar or coverage thresholds to force a pass.
- Raw and derived assets must remain separately named and separately verifiable; never replace the raw Release with the derived dataset.
