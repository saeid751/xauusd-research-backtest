# Flat XAUUSD multi-timeframe build

## Input and output layout

The canonical candle input is the existing flat directory `data/output/xauusd_all/`. It contains 566 completed-month M1 BID/ASK CSVs (283 paired months, 1,141,732,660 bytes total) named:

- `XAUUSD_YYYY-MM_M1_BID.csv`
- `XAUUSD_YYYY-MM_M1_ASK.csv`

For the currently audited completed archive, the build range is **2003-05 inclusive through 2026-11 inclusive** (283 calendar months, 566 source files). The separate December 2026 BID/ASK partial files and partial bundle are outside this completed-month range and are intentionally excluded.

Run:

```bash
python scripts/build_xauusd_timeframes_flat.py \
  --source-dir data/output/xauusd_all \
  --start-month 2003-05 \
  --end-month-exclusive 2026-12
```

By default, derived outputs are written into the same flat directory; no timeframe subfolders are created. M1 source CSVs remain untouched. Output names are:

```text
XAUUSD_YYYY-MM_M5_BID.parquet
XAUUSD_YYYY-MM_M5_ASK.parquet
...
XAUUSD_YYYY-MM_MN1_BID.parquet
XAUUSD_YYYY-MM_MN1_ASK.parquet
```

W1 bars are Monday-anchored. A weekly bar is assigned to the calendar month containing its Monday label, so the first partial week can produce one W1 file whose month label precedes the first M1 source month. Such archive-edge weekly bars are marked incomplete, never promoted to complete.

## Memory and integrity behavior

- Reads one monthly source CSV at a time; it does not concatenate the full 283-month M1 history in RAM.
- Uses the existing UTC, DST-aware XAUUSD session calendar. Out-of-session raw M1 rows remain in the original CSV and are excluded from higher-timeframe OHLCV.
- Builds M5, M15, H1, H4, D1, W1 and MN1 independently for BID and ASK.
- Reindexes expected tradable bars, retaining missing intervals as rows with missing OHLC and `is_complete=false`; it does not fabricate prices.
- Stitches W1 partial bars across calendar-month boundaries using OHLCV and source counts, and uses the full expected weekly session count.
- Checks timestamp order/uniqueness, OHLCV validity, monthly BID/ASK timestamp alignment, source-row conservation, source counts not exceeding expected counts, and Parquet read-back.
- Records source and output SHA-256, bytes, rows, complete/incomplete bar counts, missing source files, errors, source Git commit, builder hash, calendar hashes and runtime versions in `xauusd_timeframe_build_manifest.json`.
- Refuses to overwrite existing derived files unless `--overwrite` is explicitly supplied. Raw CSVs are never modified.

## Current execution evidence and remaining gate

The builder and its regression tests are checked into the research branch. A real March 2025 BID/ASK sample has been staged separately in Deepnote for a small-scale end-to-end check; it is not the canonical archive and does not certify the other 282 months.

The full archive is approximately 1.25 GB in the GitHub tree and is not mounted in the available Deepnote project. Do not start a full transfer or a full-history run until the user explicitly authorizes that heavy transfer. Do not re-download any source candles from Dukascopy. Do not merge this research branch into `main`.
