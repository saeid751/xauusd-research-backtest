# XAUUSD verified archive (2026-12-15)

This folder is a byte-exact copy of the audited XAUUSD archive. Only the folder
placement is new. No file was renamed, edited or re-created.

## Where the data comes from

- Source in the Freebuff workspace: `data/output/xauusd_all`
- Audit run that verified it: `reports/xauusd_m1_correction_audit/run_20261214T213756Z` (run id `20261214T213756Z`)
- The source tree is read only. The audit hashed all 4650 files before and after
  its work and found no change (`reports/source_integrity.json`).

## Coverage

- M1 BID/ASK CSV: 284 months, 2003-05 to 2026-12
- Full months expected: 2003-05 to 2026-11 (283 months). All are present.
- 2026-12 is a **partial period**. It is present, and it is not a full month.
- M1 rows: 10,377,230 BID and
  10,377,230 ASK.
- Derived parquet: 3950 files for
  7 timeframes (M5, M15, H1, H4, D1, W1, MN1), each side separate.
  Files per timeframe: {"D1": 564, "H1": 564, "H4": 564, "M15": 564, "M5": 564, "MN1": 564, "W1": 566}

## Folder layout

```
raw/M1/BID/                  M1 BID candles, one CSV per month
raw/M1/ASK/                  M1 ASK candles, one CSV per month
raw/monthly_bundles/         original monthly tar.gz bundles (bid/ask CSV + manifest inside)
derived/M5/BID/ ...          derived candles, one parquet per month and side
derived/M15/  M15, H1, H4, D1, W1, MN1 follow the same pattern
archive_metadata/            the archive's own manifest, QC report and hash list
reports/                     the audit run artifacts plus LATEST_RUN.json and RUN_NOTES.md
MANIFEST.json                path, size, SHA-256, kind, period and status of every file
```

The proposed layout had no `MN1` node and no place for the tar.gz bundles or the
archive-level metadata. Those three items are kept under their own nodes. The
layout note in `MANIFEST.json` records this.

## How the data was extracted

The project extracted Dukascopy M1 bid and ask candles per month and wrote them
as CSV, with one file per month and side. Timestamps are epoch milliseconds.
Derived timeframes were built from those M1 candles and stored as parquet. This
copy step did not download or re-extract anything.

## QA status

| Check | Result |
|---|---|
| Structural (records, timestamps, order, OHLC, BID/ASK parity, spread) | PASS |
| Temporal completeness | INCOMPLETE |
| Overall | NEEDS_REVIEW |

The archive is **not** complete and **not** free of gaps.

- Gaps found: 3062
- Gaps with no evidence: 118
  (1210 missing minutes) in
  38 months:
  2003-08, 2003-10, 2004-06, 2005-09, 2005-11, 2005-12, 2006-02, 2006-04, 2006-05, 2007-01, 2007-02, 2007-04, 2007-05, 2007-07, 2007-08, 2007-09, 2007-10, 2007-11, 2007-12, 2008-01, 2008-03, 2008-04, 2008-05, 2008-07, 2008-11, 2009-04, 2009-06, 2009-08, 2009-10, 2010-12, 2011-04, 2012-04, 2019-04, 2020-02, 2023-08, 2024-03, 2024-10, 2024-12
- Those gaps keep the label `unresolved_no_evidence`. No holiday label and no
  extraction-error label is applied to them. See `reports/gaps_unresolved.json`.
- The 2003-08-04 stop of 7.8 hours has no record in the repository.

## Missing derived files

26 expected derived parquet files do not
exist: 12 for 2015-07 and 14 for 2026-12. `MANIFEST.json` lists each expected
filename under `expected_missing`. No empty file was created for any of them.

## Limits and known defects

- 2026-12 is partial. It is not a full month.
- `archive_metadata/file_hashes.json` lists 697 entries and no parquet file.
- `archive_metadata/final_report.md` records a SHA-256 that does not match the file on disk.
- `archive_metadata/manifest.json` lists 283 months and does not include 2026-12.
- The two `2026-12 ... _PARTIAL.csv` files are variants, not byte copies of the
  regular 2026-12 files.
- This archive is research data. It is not a trading signal and not a promise of
  completeness.

## How to check a file

```bash
sha256sum -c SHA256SUMS.txt      # not shipped; use MANIFEST.json instead
python3 - <<'PY'
import json, hashlib, pathlib
root = pathlib.Path(".")
manifest = json.loads((root / "MANIFEST.json").read_text())
bad = []
for item in manifest["files"]:
    data = (root / item["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        bad.append(item["path"])
print("checked", len(manifest["files"]), "mismatch", bad)
PY
```
