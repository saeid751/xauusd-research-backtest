# XAUUSD complete data archive — 2026-12-17

## Result

- Archive name: `XAUUSD_COMPLETE_DATA.tar.gz`
- Stable destination: GitHub Release [`xauusd-complete-data-2026-12-17`](https://github.com/saeid751/xauusd-research-backtest/releases/tag/xauusd-complete-data-2026-12-17)
- Release id: `485693594`; asset id: `893389266`; published at `2026-12-17T01:32:59Z`
- Asset URL: https://github.com/saeid751/xauusd-research-backtest/releases/download/xauusd-complete-data-2026-12-17/XAUUSD_COMPLETE_DATA.tar.gz
- Local archive path: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz` (not committed to Git)
- Archive size: `258,702,543` bytes (246.72 MiB)
- Archive SHA-256: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`
- GitHub remote digest check: `sha256:7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` = local archive SHA-256
- Archive files: `570` total = `566` raw M1 CSV data files (`283` BID + `283` ASK) + `4` metadata files (`manifest.json`, `manifest.csv`, `SHA256SUMS.txt`, `README.md`)

## Data included

- Source: Dukascopy XAU/USD historical M1, via pinned `dukascopy-node@1.52.0`; Bid and Ask kept separate.
- Time standard: UTC. Timestamps are Unix epoch milliseconds in the `timestamp` column.
- Columns: `timestamp,open,high,low,close,volume`.
- Coverage: 283 calendar months, `2003-05` through `2026-11`.
- First timestamp: `2003-05-05T00:01:00Z`.
- Last timestamp: `2026-11-30T23:59:00Z`.
- Rows: `10,364,649` BID + `10,364,649` ASK = `20,729,298` rows.
- Raw CSV bytes: `1,141,732,660`.
- Source files: `data/output/xauusd_all/XAUUSD_YYYY-MM_M1_{BID,ASK}.csv`, byte-identical to `data/raw/dukascopy/{bid,ask}/xauusd-m1-{bid,ask}-YYYY-MM-DD-YYYY-MM-DD.csv` (566/566 compared, 0 mismatches).
- Inside the archive: `bid/` and `ask/` folders with the 566 CSVs; `manifest.json` lists every file with path, canonical and source filename, side, month, rows, byte size, first/last timestamp (ms and UTC), and SHA-256; `manifest.csv` is the flat table; `SHA256SUMS.txt` covers every archive file except itself.

## Extraction and read-back test — PASS

Command:

```bash
python3 scripts/build_xauusd_complete_data_archive.py verify \
  --archive release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz \
  --source-dir data/output/xauusd_all \
  --report-out reports/storage/xauusd_complete_data_verification_2026-12-17.json
```

Result: `status = PASS`, exit 0, elapsed 36 seconds. Verification report: `reports/storage/xauusd_complete_data_verification_2026-12-17.json`.

| Check | Result |
|---|---|
| Archive extracted safely | PASS (570 expected files, 0 missing, 0 unexpected) |
| SHA-256 of archive vs sidecar | PASS |
| Metadata checksums (`README.md`, `manifest.json`, `manifest.csv`) | PASS |
| `SHA256SUMS.txt` data entries | 566 |
| Extracted files hash-matched to manifest | 566/566 |
| Extracted files hash-matched to original source files | 566/566 |
| Extracted record counts matched manifest and canonical source manifest | 566/566 |
| Rows re-read from extracted CSVs | 10,364,649 BID + 10,364,649 ASK |
| Bytes re-read from extracted CSVs | 1,141,732,660 |
| BID/ASK timestamp parity by month | 283/283 months identical |
| Coverage read-back | 283 months, 2003-05-05T00:01:00Z through 2026-11-30T23:59:00Z |
| Errors | 0 |

## Release, branch and file review

- Project protocol reviewed: `README.md`, `docs/DATA_POLICY.md`, `docs/XAUUSD_ARCHIVE_GUIDE.md`, `docs/STORAGE_ARCHITECTURE.md`, `reports/xauusd_full_archive_existing_data_audit_2026-12-16.md`, gap classification and QA reports.
- Current worktree identity: branch `fix/xauusd-unclassified-gap-certification-2026-12-16`, HEAD `d240e4fd2cd44d322dd16173fae893a542a4e6d1`. Other local branches were listed and not modified.
- Live Release metadata audit (2026-12-09): 111 Release records; 71 non-quarantine raw monthly Releases covering 62 unique months; 9 additional version records for already-represented months; 58 target months without raw monthly Release metadata; 0 raw monthly assets missing or not uploaded; 17 quarantine monthly Release tags are recorded in the month registry. v2 is preferred over v1 where both exist.
- Live Release check on 2026-12-17: newest records were still the draft 10-year archive from 2026-12-10 and the 2026-12-09 research Release; no monthly Release was modified or deleted.
- Local monthly bundle comparison: 120/120 `manifest_120_month` bundle months match canonical M1 hashes; the 21-month recovery set has 20 valid months and 1 defective month (`2026-11`); the 20 shared ten-year/recovery months have identical BID/ASK CSV content despite different bundle hashes.
- Independent branch: `data/xauusd-complete-archive-2026-12-17`, created locally from `d240e4fd` in `.worktrees/xauusd-complete-data-2026-12-17`; local commits `03a8b93d` (builder/verifier and manifest/build/verification reports) and `dc66ce23` (release report and JSON). No merge to `main`. The chat Git integration had pointed the remote branch at the chat HEAD `3d53de24`; the archive script and reports were added to the remote branch through the GitHub file API, and the release tag was updated to the resulting commit. No pre-existing branch, Release or data was modified or deleted.
- Archive uploaded through GitHub integration and published only after the remote asset size and digest matched the local archive. To pass the local bytes to the integration file service, a new private Kaggle transport dataset `kbpl751/xauusd-complete-data-20261217` was created with one file, `XAUUSD_COMPLETE_DATA.tar.gz.bin` (258,702,543 bytes). The GitHub Release is the final durable destination; this transport copy can be removed later if desired. No market data was downloaded from any provider and no existing data, folder, Release or version was deleted.

## Excluded or incomplete items (nothing was deleted)

- `XAUUSD_2026-12_M1_{BID,ASK}_PARTIAL.csv`: incomplete partial month; BID 12,581 rows vs ASK 12,586 rows; 5 ASK-only timestamps; excluded.
- `XAUUSD_2026-12_M1_{BID,ASK}.csv`: second variant of the incomplete 2026-12 period; outside the 283 complete months; excluded.
- `data/corrected/xauusd_m1`: uncertified candidate. 562/568 files are byte-identical to canonical; 6 files differ: 2012-12 BID/ASK have 53 extra rows at 2012-12-25 23:06–23:59 UTC, 2019-03 BID/ASK have 60 extra rows at 2019-03-10 23:00–23:59 UTC, and 2026-12 BID/ASK are partial variants; volume fields are reformatted as floats. Excluded in favor of byte-preserved canonical raw files.
- `data/xauusd/2025/01/*.csv`: invalid 977-byte, 20-row sample marked `INVALID_SAMPLE_DO_NOT_USE`; excluded.
- `data/xauusd/2026-12/manifest.json`: older partial snapshot; excluded.
- Duplicate `data/archive/xauusd/monthly/xauusd-*.tar.gz` monthly bundles (including 20 shared ten-year/recovery copies): not included a second time; source bundles remain untouched.
- Derived M5–MN1 Parquet layer: derived and incomplete (correction audit reports 26 missing derived files and unresolved gaps); not part of this raw M1 archive; left untouched.
- Quarantine Releases and session-only/research Releases: classified as not valid raw source and not used; not modified or deleted.
- 9-byte files: none found in the XAUUSD raw data directories.

## Remaining known limitations

- Raw gaps are preserved; no candle was inserted, forward-filled, or synthesized.
- The 2026-12-16 audit records 127 incomplete expected-open months per side and 812 unclassified gap runs (697,020 missing minutes per side). Certification remains `BLOCKED` for gap completeness.
- The 2003–2011 M1 archive remains `UNVERIFIED` for pre-live-launch session/provenance purposes.
- 17 zero-volume non-flat rows per side in 2015-07 remain an `UNRESOLVED_VOLUME_SEMANTICS` warning; raw values are preserved.
- December 2026 remains partial and outside the completed archive.
- This archive is a raw-data archive; it does not certify derived timeframes or any strategy/backtest result.
