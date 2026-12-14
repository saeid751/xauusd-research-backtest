# XAUUSD M1 archive audit - final report (run 20261214T213756Z)

## 1. Run identity

- Run id: `20261214T213756Z`
- **Every artifact of this run is in this one directory:** `reports/xauusd_m1_correction_audit/run_20261214T213756Z`
- Source archive (read only): `data/output/xauusd_all`
- Source files changed by this run: none (see section 9)
- Kaggle: nothing uploaded, nothing published

## 2. Verdict

| Check | Result |
|---|---|
| Structural (records, timestamps, order, OHLC, BID/ASK parity, spread) | **PASS** |
| Temporal completeness | **INCOMPLETE** |
| **Overall archive verdict** | **NEEDS_REVIEW** |

Structural and temporal results are separate. A month with an unresolved gap is never reported as complete.

## 3. Artifacts of this run (verified on disk)

| Artifact | Path | Size (bytes) | SHA-256 | Exists |
|---|---|---|---|---|
| `sha256_manifest.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/sha256_manifest.json` | 902198 | `db3c9b2ee65e364df107633c5363d1b1e8301576e05fc1d511b9b7258d206507` | yes |
| `inventory.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/inventory.json` | 1130463 | `f184267a49074d8545396bf4ab16fdfdb33cc35896ab02a67badaa707d377fca` | yes |
| `derived_register.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/derived_register.json` | 1251114 | `9d05d87a8ad55e714f8b791a9eee632d1510c76e3fae069c349970a3023d9b3b` | yes |
| `evidence_search.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/evidence_search.json` | 56504 | `b495a1887a705cb28cc047ab44cfbf828c905cc70bb5512ef146d39cc5d96a5a` | yes |
| `per_file.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/per_file.json` | 561138 | `2051b75aefeec15c910f080d4db52e9b1214ddeba8dd87e822c0779f991ba30f` | yes |
| `gaps_all.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_all.json` | 1659220 | `c7b85f6f12de2a203e3c7b2ebe9854c588713fc179bc68455b727d552f00b862` | yes |
| `gaps_unresolved.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_unresolved.json` | 70850 | `56c2e220814fc7ee89816db81fad8bc1fd9c45f77b53ad3081b049c4a8c859a4` | yes |
| `gaps_over_one_day.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_over_one_day.json` | 1604004 | `a39da8a5083679d4b7978fcc1ddcabafe5d0371dd9a917cf68bdbb92af95ecbd` | yes |
| `readback_verification.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/readback_verification.json` | 146546 | `a4d4a439eebc00cc70a3a71e742f5e95f1f90d8834637db38d90333534f63b21` | yes |
| `source_integrity.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/source_integrity.json` | 1391488 | `8cdac722ae5603cde52aa1df8f4beef80dc39c4f01ee93df7cf533b637a6b2b6` | yes |
| `summary.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/summary.json` | 6800 | `b71b3a57fdd375aeb000773cb0160a7632d9ba1d85cc848bf55d8feb3d26a67f` | yes |
| `audit.md` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/audit.md` | 543568 | `1e9675135fa4e5e9d90e5a39be577201b533e8c83d7d73b3aed3bb67c62c6926` | yes |
| `artifacts_manifest.json` | `reports/xauusd_m1_correction_audit/run_20261214T213756Z/artifacts_manifest.json` | see file | see file | yes |

This report cannot record its own SHA-256 inside itself: the value would change the file it describes. For that reason the report is hashed in `artifacts_manifest.json`, which is written after this file and then re-read from disk to prove the recorded size and SHA-256 match. No stale value is published anywhere.

## 4. Inventory and hash manifest coverage

- Files on disk: **4650** (1437919677 bytes)
- By kind: `{'parquet': 3950, 'csv': 573, 'json': 5, 'md': 1, 'gz': 121}`
- `sha256_manifest.json` entries: **4650** - every file on disk, including **3950 parquet files**
- Zero-byte files: `none`
- Subdirectories in source: `none`
- Byte-duplicate files: **0** groups

### Archive's own metadata, checked

- `file_hashes.json` lists 697 entries and **0 parquet files**. The archive holds 3950 parquet files, so that record does not cover the derived layer. This run's `sha256_manifest.json` does.
- Recorded SHA-256 not matching disk: `['file_hashes.json', 'final_report.md']`
- Names in `file_hashes.json` but missing on disk: `none`
- Months on disk not in `manifest.json`: `['2026-12']`
- Months in `manifest.json` but missing on disk: `none`

## 5. Files 568 vs 566

- M1 files on disk: **568** (284 BID + 284 ASK)
- Months on disk: **284** (2003-05 ... 2026-12)
- Months in the expected range: 283, so M1 files inside that range: **566**
- Difference: **2** = `XAUUSD_2026-12_M1_BID.csv, XAUUSD_2026-12_M1_ASK.csv`
- Missing months inside the expected range: `none`

The earlier 566 counted 283 months x 2 sides inside 2003-05..2026-11. The directory holds 568 because 2026-12 also has a BID and an ASK M1 file. Both sit outside the expected month range and are not listed in manifest.json (283 months) or qc_report.json (283+283). 2026-12 is the PARTIAL period.

- 2026-12 variants: `XAUUSD_2026-12_M1_ASK_PARTIAL.csv, XAUUSD_2026-12_M1_BID_PARTIAL.csv`. a second 2026-12 copy exists next to the regular file and differs from it (717343 B vs 713815 B for BID); a variant, not a byte copy.

## 6. Derived timeframe register

Register file: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/derived_register.json` (per month x timeframe x side, with size and SHA-256 for every present file).

- Expected: **3976** files (284 months x 7 timeframes x 2 sides)
- Present: **3950**
- Missing: **26**
- Missing by month: `{'2015-07': 12, '2026-12': 14}`
- Missing by timeframe: `{'D1': 4, 'H1': 4, 'H4': 4, 'M15': 4, 'M5': 4, 'MN1': 4, 'W1': 2}`

Named missing entries (expected filename, absent from disk):

| Expected file | Month | Timeframe | Side | M1 source present |
|---|---|---|---|---|
| `XAUUSD_2015-07_D1_BID.parquet` | 2015-07 | D1 | BID | yes |
| `XAUUSD_2015-07_D1_ASK.parquet` | 2015-07 | D1 | ASK | yes |
| `XAUUSD_2015-07_H1_BID.parquet` | 2015-07 | H1 | BID | yes |
| `XAUUSD_2015-07_H1_ASK.parquet` | 2015-07 | H1 | ASK | yes |
| `XAUUSD_2015-07_H4_BID.parquet` | 2015-07 | H4 | BID | yes |
| `XAUUSD_2015-07_H4_ASK.parquet` | 2015-07 | H4 | ASK | yes |
| `XAUUSD_2015-07_M15_BID.parquet` | 2015-07 | M15 | BID | yes |
| `XAUUSD_2015-07_M15_ASK.parquet` | 2015-07 | M15 | ASK | yes |
| `XAUUSD_2015-07_M5_BID.parquet` | 2015-07 | M5 | BID | yes |
| `XAUUSD_2015-07_M5_ASK.parquet` | 2015-07 | M5 | ASK | yes |
| `XAUUSD_2015-07_MN1_BID.parquet` | 2015-07 | MN1 | BID | yes |
| `XAUUSD_2015-07_MN1_ASK.parquet` | 2015-07 | MN1 | ASK | yes |
| `XAUUSD_2026-12_D1_BID.parquet` | 2026-12 | D1 | BID | yes |
| `XAUUSD_2026-12_D1_ASK.parquet` | 2026-12 | D1 | ASK | yes |
| `XAUUSD_2026-12_H1_BID.parquet` | 2026-12 | H1 | BID | yes |
| `XAUUSD_2026-12_H1_ASK.parquet` | 2026-12 | H1 | ASK | yes |
| `XAUUSD_2026-12_H4_BID.parquet` | 2026-12 | H4 | BID | yes |
| `XAUUSD_2026-12_H4_ASK.parquet` | 2026-12 | H4 | ASK | yes |
| `XAUUSD_2026-12_M15_BID.parquet` | 2026-12 | M15 | BID | yes |
| `XAUUSD_2026-12_M15_ASK.parquet` | 2026-12 | M15 | ASK | yes |
| `XAUUSD_2026-12_M5_BID.parquet` | 2026-12 | M5 | BID | yes |
| `XAUUSD_2026-12_M5_ASK.parquet` | 2026-12 | M5 | ASK | yes |
| `XAUUSD_2026-12_MN1_BID.parquet` | 2026-12 | MN1 | BID | yes |
| `XAUUSD_2026-12_MN1_ASK.parquet` | 2026-12 | MN1 | ASK | yes |
| `XAUUSD_2026-12_W1_BID.parquet` | 2026-12 | W1 | BID | yes |
| `XAUUSD_2026-12_W1_ASK.parquet` | 2026-12 | W1 | ASK | yes |

This is why the temporal layer is not reported as complete: 2015-07 has M1 data but no D1/H1/H4/M15/M5/MN1 parquet, and 2026-12 has no derived parquet at all.

## 7. Gap analysis

- Rule: consecutive M1 candles more than 60 s apart; a 120 s step = 1 missing candle
- Total gaps: **3062**
- By classification: `{'daily_session_break_recurring': 482, 'weekly_weekend_schedule': 2380, 'unresolved_no_evidence': 118, 'documented_close_override': 18, 'documented_good_friday_closure': 10, 'documented_holiday_break': 54}`
- Missing minutes in documented windows: 3774772
- Missing minutes with no evidence: **1210**
- Size buckets: `{'120s_exactly_one_candle': 420, '121s_to_5min': 154, '5min_to_1h': 178, '1h_to_1day': 14, 'over_1day': 2296}`
- Gaps over one day: 2296 (unresolved 0)
- Months with explained gaps only: 246
- Months with unresolved gaps: 38 `['2003-08', '2003-10', '2004-06', '2005-09', '2005-11', '2005-12', '2006-02', '2006-04', '2006-05', '2007-01', '2007-02', '2007-04', '2007-05', '2007-07', '2007-08', '2007-09', '2007-10', '2007-11', '2007-12', '2008-01', '2008-03', '2008-04', '2008-05', '2008-07', '2008-11', '2009-04', '2009-06', '2009-08', '2009-10', '2010-12', '2011-04', '2012-04', '2019-04', '2020-02', '2023-08', '2024-03', '2024-10', '2024-12']`
- Months with no gap at all: 0

Files: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_all.json`, `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_unresolved.json`, `reports/xauusd_m1_correction_audit/run_20261214T213756Z/gaps_over_one_day.json`.

## 8. Repository search for calendar evidence

File: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/evidence_search.json`. Scanned 6 windows that had no `data/calendar` record.

| Window (UTC) | Business day inside | Good Friday by computus | Repo evidence |
|---|---|---|---|
| 2003-08-04 16:13:00+00:00 -> 2003-08-05 00:00:00+00:00 | none | None | not found |
| 2013-03-28 20:59:00+00:00 -> 2013-03-31 00:00:00+00:00 | 2013-03-29 | 2013-03-29 | found |
| 2014-04-17 20:59:00+00:00 -> 2014-04-20 00:00:00+00:00 | 2014-04-18 | 2014-04-18 | found |
| 2015-04-02 20:59:00+00:00 -> 2015-04-05 00:00:00+00:00 | 2015-04-03 | 2015-04-03 | found |
| 2016-03-24 20:59:00+00:00 -> 2016-03-27 00:00:00+00:00 | 2016-03-25 | 2016-03-25 | found |
| 2017-04-13 20:59:00+00:00 -> 2017-04-16 00:00:00+00:00 | 2017-04-14 | 2017-04-14 | found |

Citations for the windows where evidence was found:

- 2013-03-28 20:59:00+00:00 -> 2013-03-31 00:00:00+00:00
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13812` - "from": "2013-03-28T20:59:00+00:00",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13824` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13815` - "2013-03-29",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13824` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13819` - "2013-03-29"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13824` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13823` - "date": "2013-03-29",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:13824` - "name": "Good Friday"
- 2014-04-17 20:59:00+00:00 -> 2014-04-20 00:00:00+00:00
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14737` - "from": "2014-04-17T20:59:00+00:00",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14749` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14740` - "2014-04-18",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14749` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14744` - "2014-04-18"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14749` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14748` - "date": "2014-04-18",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:14749` - "name": "Good Friday"
- 2015-04-02 20:59:00+00:00 -> 2015-04-05 00:00:00+00:00
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15574` - "from": "2015-04-02T20:59:00+00:00",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15586` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15577` - "2015-04-03",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15586` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15581` - "2015-04-03"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15586` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15585` - "date": "2015-04-03",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:15586` - "name": "Good Friday"
- 2016-03-24 20:59:00+00:00 -> 2016-03-27 00:00:00+00:00
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16428` - "from": "2016-03-24T20:59:00+00:00",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16440` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16431` - "2016-03-25",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16440` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16435` - "2016-03-25"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16440` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16439` - "date": "2016-03-25",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:16440` - "name": "Good Friday"
- 2017-04-13 20:59:00+00:00 -> 2017-04-16 00:00:00+00:00
  - `qa/tests/test_market_sessions.py:55` - pd.Timestamp("2017-04-14T21:00:00Z"))
  - `qa/tests/test_market_sessions.py:47` - def test_documented_dukascopy_good_friday_bullion_closure_is_expected(self):
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17318` - "from": "2017-04-13T20:59:00+00:00",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17330` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17321` - "2017-04-14",
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17330` - "name": "Good Friday"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17325` - "2017-04-14"
  - `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json:17330` - "name": "Good Friday"

The rule that produces the closure window is in `market_sessions.py`:

- `market_sessions.py:31` - def _easter_sunday(year: int) -> date:
- `market_sessions.py:46` - def _good_friday(year: int) -> date:
- `market_sessions.py:228` - good_friday = _good_friday(day.year)
- `market_sessions.py:232` - yield close_start.astimezone(UTC), close_end.astimezone(UTC), "good_friday"
- `tests/test_market_sessions.py:46` - def test_documented_dukascopy_good_friday_bullion_closure_is_expected(self):
- `tests/test_market_sessions.py:49` - self.assertEqual(is_expected_regular_closure(start, end), "good_friday")

After the search, **118 gap(s) still have no evidence**. They keep the label `unresolved_no_evidence`. No holiday label and no extraction-error label is applied to them.

## 9. Source tree integrity (before / after)

File: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/source_integrity.json`

- Files hashed before: 4650
- Files hashed after: 4650
- Changed: `none`
- Added: `none`
- Removed: `none`
- **Source unchanged: True**

## 10. Independent read-back

File: `reports/xauusd_m1_correction_audit/run_20261214T213756Z/readback_verification.json`

- M1 files re-read: 568
- Size, rows, first/last timestamp and SHA-256 all match: 568
- Mismatch: 0

## 11. Still open

- derived parquet layer is incomplete (named entries in derived_register.json)
- the archive's own file_hashes.json does not cover any parquet file
- the archive's own recorded hash for final_report.md does not match the file
- 2026-12 is a partial period (not a full month)
- some gaps are still unresolved

Overall verdict stays **NEEDS_REVIEW**. The structural result is **PASS** on its own.