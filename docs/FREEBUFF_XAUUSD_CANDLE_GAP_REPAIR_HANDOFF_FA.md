# Freebuff handoff — XAUUSD candle-gap repair (2026-12-12)

## Mission and hard constraints

Fix the unresolved expected-open M1 gaps in the existing XAUUSD archive and make the extraction pipeline reject the same class of defect in future downloads.

- Work only on branch `fix/xauusd-candle-gap-root-cause-2026-12-12` and preserve the existing PR/research branch history.
- Do not modify `main` or merge any branch.
- Do not delete, overwrite, or re-download the immutable 283-month raw archive as a whole.
- Do not synthesize candles, forward-fill prices, interpolate OHLC, or silently mark gaps as holidays.
- Keep BID and ASK separate. Verify exact timestamp parity.
- Do not run ICT/setup backtests. Data certification is the only current gate.
- First use the existing Kaggle dataset mount `kbpl751/xauusd-historical-archive-20261210`; do not download another copy.

## Known state to reproduce

- Canonical raw history: 283 completed months, 2003-05 through 2026-11; 566 M1 BID/ASK files.
- The first available raw M1 timestamp is `2003-05-05T00:01:00Z`; expected-session audits/builds must exclude earlier dates, not report them as missing candles.
- `-fl` includes zero-volume flat candles but does not establish that every zero-volume bar must have flat OHLC. Dukascopy's FAQ defines candle volume as the sum of Best Bid or Best Ask volumes in the period; the semantics of the 17 July 2015 zero-volume/non-flat rows remain unresolved. Preserve their OHLC and volume exactly, validate price geometry independently, and record `UNRESOLVED_VOLUME_SEMANTICS`. Price-only research may consider the OHLC after time-gap certification; volume-dependent research must flag/exclude these volume observations. Never flatten OHLC or fabricate volume. The manifest records zero-volume flat and non-flat counts separately.
- Dukascopy's current published JForex session table lists XAU (Gold) at 18:00–17:00 America/New_York; its candle-formation guide says M1 is not shifted by session alignment. Dukascopy dates the Gold live-account launch to 2011-04-08; the current live schedule does not establish historical 2003–2010 hours. Treat the pre-2011 session regime as UNVERIFIED and do not classify those intervals using the current schedule without dated evidence. This also does not prove that every live open minute must contain a bar. See the official [Trading Sessions](https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions), [Candle Formation](https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions-logic), [History ticks](https://wiki.dukascopy.com/en/development/strategy-api/historical-data/history-ticks), and [Gold live-account launch](https://www.dukascopy.com/swiss/english/about/ournews/) sources.
- Existing raw archive SHA-256 verification was PASS for all 566 files.
- Existing MTF build: 3,964 Parquet outputs; 4,845,506 bars; 10,998 incomplete bars; status `PASS_WITH_INCOMPLETE_BARS` (not certified).
- Corrected Kaggle version 3 audit (same existing mounted dataset; read-only): 283/283 months; 0 missing BID/ASK files; 0 manifest integrity failures; 0 BID/ASK unmatched timestamps; 5,404 scheduled-open minutes without an M1 row per side (10,808 side-minutes total), in 630 runs per side. Because the downloader uses `-fl`, these are candidate source omissions or historical session-calendar errors. Audit status `BLOCKED` pending exact closure evidence or recovery.
- Preserve existing raw files byte-for-byte; any recovered file must be staged separately and compared before replacement.
- These expected-open gaps are not yet proven provider omissions: the pre-2016 schedule is partly a generic proxy and an empty M1 minute may represent no tick. Keep them unclassified until instrument-specific historical evidence or a tick-level check resolves them.

## Step 1 — run preflight tests

From repository root, on this branch:

```bash
python -m unittest tests.test_build_xauusd_timeframes_flat tests.test_audit_xauusd_raw_m1_gaps -v
```

Also run the existing extraction tests:

```bash
python -m unittest tests.test_extraction_logic tests.test_market_sessions -v
```

Do not continue if a test fails; fix the code and add a regression test.

## Step 2 — read-only full-history raw M1 audit

Use the already-mounted archive path. Example:

```bash
python scripts/audit_xauusd_raw_m1_gaps.py \
  --source-dir /kaggle/input/datasets/kbpl751/xauusd-historical-archive-20261210 \
  --start-month 2003-05 \
  --end-month-exclusive 2026-12 \
  --manifest data/output/xauusd_all/manifest.json \
  --output reports/data_quality/xauusd_raw_m1_gap_audit_2003-05_2026-11.json
```

The script is read-only. With `--manifest`, it also verifies each raw file's SHA-256, byte size, row count and first/last timestamp against the canonical 283-month manifest. It lists every expected-open missing M1 run by month and side and checks BID/ASK timestamp parity. It must not be used to auto-create prices.

## Step 3 — classify every gap using evidence

For each missing interval:

1. If an authoritative, instrument-specific provider/exchange schedule proves a closure, add only that exact UTC interval to `data/calendar/xauusd_documented_overrides.json`, with source URL, reason, and test. Do not extrapolate a single year to other years.
2. If the interval is inside the expected tradable session and no authoritative closure evidence exists, keep it `UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR`. This means only that no M1 row exists at that minute; it does not prove that Dukascopy omitted a candle, because there may have been no quote tick. Do not change the calendar to hide it.
3. For a confirmed provider-data omission, prepare a narrowly scoped recovery request for only the affected month/side or exact provider-supported range. Never start a full-history re-download. Preserve original bytes and record old/new hashes, row counts, timestamps, and source provenance.
4. A recovery is accepted only if BID/ASK timestamp parity, OHLCV invariants, timestamp order/uniqueness, monthly coverage, and hash/manifest checks pass. Never overwrite or move a canonical raw file; preserve it byte-for-byte and publish any recovered candidate through a separately reviewed, no-clobber archival procedure.

## Step 4 — rebuild and certify

After all gaps are either supported closures or recovered source rows:

```bash
python scripts/audit_xauusd_raw_m1_gaps.py --source-dir /path/to/existing/archive --start-month 2003-05 --end-month-exclusive 2026-12 --output reports/data_quality/xauusd_raw_m1_gap_audit_2003-05_2026-11.json
python scripts/build_xauusd_timeframes_flat.py --source-dir /path/to/existing/archive --start-month 2003-05 --end-month-exclusive 2026-12 --output-dir /path/to/derived --overwrite
```

Review `xauusd_timeframe_build_manifest.json`. Required final conditions:

- `unclassified_expected_open_m1_gap_minutes_total == 0`;
- `unclassified_expected_open_m1_gap_minutes_by_side.BID == 0` and ASK == 0;
- `missing_source_files == []`, `errors == []`, and all 283 BID/ASK month pairs pass;
- BID and ASK timestamp indexes match exactly (zero BID-only and zero ASK-only rows); one unmatched timestamp blocks monthly publishing and strict archive certification;
- all seven timeframes exist for both sides, BID/ASK indexes match, all Parquet files read back and hashes match;
- no complete bar has unequal source/expected M1 counts or invalid OHLCV;
- incomplete archive-edge bins remain flagged and are excluded by `load_complete_bars`; no internal expected-open source gap remains;
- manifest `archive_certified == true` and status is PASS or PASS_WITH_INCOMPLETE_BARS only for documented archive-edge partial bins.

## Step 5 — future extraction guard

The canonical downloader must structurally validate every newly downloaded CSV (schema, minimum plausible month row count, timestamp ordering/uniqueness/range, numeric finite OHLCV, OHLC geometry, and file size). In pinned `dukascopy-node@1.52.0`, `-fl` means include zero-volume flat candles; it does not guarantee one row for every scheduled-open minute. Therefore expected-open coverage and missing runs must be measured and reported, but they must not alone reject a structurally valid download or be interpreted as proof of provider data loss. The independent full-history gap audit remains the certification gate: every missing expected-open interval must be classified using dated instrument-specific session/provider evidence or independent tick/source evidence. Do not synthesize or forward-fill missing rows. Zero-volume non-flat OHLC is recorded as unresolved volume semantics, not an automatic price-OHLC failure; the monthly packager must preserve the provider's zero volume and validate OHLC geometry independently. The monthly packager and strict existing-data validator must require exact BID/ASK timestamp parity. Existing canonical raw files must be reused without network access and separately audited. If a structural or BID/ASK integrity check fails, mark the month FAILED and do not publish it.

## Reporting

Commit code/tests/docs on this branch. Report exact test counts, audit output path and SHA-256, missing minutes by side, top gap runs, calendar evidence added (with source), recovered months (if any), MTF counts and hashes, and unresolved blockers. Do not report PASS while any expected-open gap is unclassified.

- Archive-derived exact-date closure overrides now cover the 2013-11-29 Thanksgiving Friday early close (BID/ASK last M1 at 18:42 UTC; next session 2013-12-01 23:00 UTC) and 2014-12-24 Christmas Eve early close (BID/ASK last M1 at 18:44 UTC; next session 2014-12-25 23:00 UTC). They are documented in `data/calendar/xauusd_documented_overrides.json` and are not extrapolated to other years.
- The 2003-08-04 archive has two separate unclassified expected-open gaps on both BID and ASK: 16:14–20:59 UTC (286 minutes) and 22:00–23:59 UTC (120 minutes), totaling 406 expected-open minutes per side. The first ends at the 21:00 UTC session close; the second is a separate missing interval after the modeled reopen. No closure evidence is verified for either interval. A small Dukascopy tick endpoint probe failed DNS resolution in Kaggle; no source recovery was attempted and no raw data was changed.


## 2026-12-13 — session-regime and packaging corrections

- Dukascopy's company-news archive dates the live Gold (XAU/USD) launch to 2011-04-08. The 2003-2011 historical series must not inherit the live-product weekly/daily session calendar without dated historical provenance.
- Dukascopy's official trading-hours page specifies a US-national-holiday closure for XAU/USD (17:00-21:00 GMT in summer / 18:00-22:00 GMT in winter). The 13:00-17:00 New York fallback is applied only outside exact provider-calendar coverage; exact provider entries supersede it. Columbus Day and Veterans Day are not in the major-market holiday set. Good Friday is not assumed closed without a dated provider entry. A missing expected-open minute remains unclassified; it is not proof of provider loss.
- Pre-launch MTF bars now carry `session_model_status=UNVERIFIED_PRE_LAUNCH` and cannot be marked complete. `load_complete_bars` rejects legacy Parquet files without the new status field, requiring a rebuild before research use.
- Monthly packaging now preserves geometrically valid zero-volume/non-flat OHLC and records unresolved volume semantics. Expected-open coverage and longest-gap values are diagnostics, not raw-bundle rejection gates. Bundle integrity is independent from price-only and volume-dependent research eligibility.
- Bundle verification now requires exact BID/ASK timestamp parity; no 99.99% tolerance. Bundle creation and raw restore use no-clobber publication.
- Do not run full-history Kaggle audit or MTF rebuild against existing data until the exact current source files are staged in a read-only execution. Never overwrite the canonical raw archive.


### Historical-price evidence nuance

Dukascopy's Q2 2015 quarterly report contains an XAU/USD weekly chart spanning approximately 2008-2015. This proves that Dukascopy published pre-live-launch historical gold prices by 2015; it does **not** prove the provenance or session calendar of this project's pre-2011 M1 rows. Therefore, 2011-04-10 22:00 UTC is only the conservative start of the documented live-product session model, not the beginning of all usable XAU/USD price history. Keep pre-launch M1 bars unverified until their source and historical session rules are established.
