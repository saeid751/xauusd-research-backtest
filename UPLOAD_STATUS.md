# XAUUSD Archive and Upload Status — 2026-12-10

> **Evidence provenance:** The local filesystem, manifest, CSVs, loader, and QC results below are reported by the user's Freebuff execution output pasted into ChatGPT on 2026-12-10. This GitHub-connected session cannot inspect the Freebuff workspace directly, so these local results are recorded as **Freebuff-reported and not independently re-hashed here**. GitHub documentation changes are made only on the existing research branch; nothing is merged to main.

## Latest reported local archive status

- Canonical manifest: `data/archive/xauusd/monthly/manifest_120_month.json`
  - Reported size: 138,186 bytes
  - Reported SHA-256 prefix: `87dae265...`
- CSV manifest: `manifest_120_month.csv`
  - Reported size: 189 bytes
  - Reported SHA-256 prefix: `105ee07e...`
- Canonical coverage: **120/120 unique months**, 2016-12 through 2026-11.
- Canonical bundles: **120/120 PASS**, with no duplicate months reported.
- Hash verification: **120/120 bundles match**; **240/240 Bid/Ask CSV files match** the manifest; zero mismatches reported.
- Loader: **PASS**; 4,388,999 Bid rows read in 21.10 seconds, zero errors reported.
- Data range: 2016-12-01 00:00 UTC through 2026-11-30 23:59 UTC.
- The eight previously disputed months are separately reported QC PASS (details below).
- The earlier 132 physical bundles represented overlapping candidate sets. The latest report says the canonical manifest contains 120 unique month bundles; the 21-month period is a slice of the same archive, not 21 additional canonical months.

## Eight previously missing / disputed months

Freebuff reports all eight now physically present and QC PASS:

| Month | Latest reported QC |
|---|---|
| 2018-02 | PASS |
| 2019-03 | PASS |
| 2019-07 | PASS |
| 2019-09 | PASS |
| 2019-11 | PASS |
| 2024-07 | PASS |
| 2024-10 | PASS |
| 2026-11 | PASS |

The reported checks include Bid/Ask timestamp alignment, no BID_ONLY/ASK_ONLY timestamps, valid OHLC, non-negative volume, and sorted unique timestamps. Per-month row counts, date bounds, and full hashes were said to have been printed in Freebuff, but were not included in the pasted final summary; they remain to be captured in a durable detailed QC artifact.

## December 2026 partial data

December 2026 is separate from the 120 complete months and is **not QC complete**.

- Bid rows reported: 12,581
- Ask rows reported: 12,586
- Five Ask-only timestamps reported:
  - 2026-12-03 23:59 UTC
  - 2026-12-06 23:59 UTC
  - 2026-12-07 23:59 UTC
  - 2026-12-09 23:59 UTC
  - 2026-12-10 19:46 UTC
- Raw Ask data reportedly left unchanged.
- These five timestamps are not complete Bid/Ask candles and must not be silently treated as valid paired bars. Keep December 2026 as a separate partial-month dataset until reconciled.

## Reports created locally (Freebuff-reported)

- `reports/backtests/xauusd_archive_final_status.json`
  - 5,020 bytes
  - SHA-256 prefix: `2057c3d3...`
- `reports/backtests/xauusd_archive_final_summary.csv`
  - 56,060 bytes
  - SHA-256 prefix: `1d3aaba9...`

The complete SHA-256 values and file contents were not included in the pasted summary. Do not treat abbreviated hashes as sufficient for a remote integrity check.

## Upload status and authentication blockers

No credentials were found in the Freebuff environment during the reported check:

- GitHub: no `GITHUB_TOKEN`, `GH_PRIVATE_KEY`, `GITHUB_APP_ID`, or `GH_PRIVATE_KEY_PATH`.
- Kaggle: no `KAGGLE_USERNAME`, `KAGGLE_KEY`, or `KAGGLE_API_TOKEN`; `~/.kaggle/access_token` absent (directory reported empty).
- GitHub Release #476967957 and Kaggle dataset `saeid751/xauusd-10year-archive` have **not** received the archive according to the report.

Do not paste secrets into chat or commit them. Configure secrets only in Freebuff's secure project settings. Do not change billing, enable paid services, or incur costs.

## Remaining work

1. Preserve the reported 120-month canonical archive and raw files; do not re-extract or overwrite already verified data.
2. Persist the full month-by-month QC table, including exact Bid/Ask row counts, first/last UTC timestamps, complete SHA-256 values, and QC checks for all 120 months. The pasted summary does not contain these detailed values.
3. Independently validate the five December 2026 Ask-only timestamps against source files and retain them as unmatched observations unless a legitimate matching Bid record is found. Do not fabricate or interpolate Bid bars.
4. Configure the missing GitHub and Kaggle credentials securely inside Freebuff. Then perform a small test upload/download and compare full remote SHA-256 values before bulk transfer.
5. Upload the verified archive to GitHub and to one flat Kaggle folder named `xauusd_all/`; verify remote inventory, sizes, and hashes for every file.
6. Run a loader test against the remote Kaggle copy and a deterministic smoke backtest. The reported local loader test is not a substitute for remote verification.
7. Keep all work on the existing research branch / draft PR. Do not merge to `main`.

## Current decision

**LOCAL 120-MONTH ARCHIVE AND LOADER REPORTED PASS / DECEMBER 2026 PARTIAL / REMOTE UPLOAD BLOCKED BY MISSING SECRETS / REMOTE INTEGRITY AND BACKTEST NOT YET VERIFIED.**

The next actionable blocker for upload is secure credential configuration in Freebuff. The remaining local documentation task is to persist the full detailed QC table and complete hash values, which were omitted from the pasted summary.
