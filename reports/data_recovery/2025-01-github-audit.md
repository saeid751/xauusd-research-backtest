# GitHub audit: XAUUSD January 2025 data integrity

**Status: BLOCKED — no valid full January 2025 Bid/Ask dataset is currently present in the inspected repository refs or retrievable Actions artifacts.**

This audit was read-only with respect to existing market data. No extraction, re-download, deletion, or replacement was performed.

## 1. Main branch: files exist, but are not the claimed dataset

Commit: `61f8a8fbb3ea11793688f9225cc4db1aec5052ce`

Commit message claims:
- Bid: 1,747,287 bytes; SHA-256 `f96ebd0b4d68e841abb1e27fda2c9245b49ee4b2c3fd07fb54328d5119c093ec`
- Ask: 1,747,165 bytes; SHA-256 `eb3a85846ed35e43ca8c007c8714c72b90643290449890827e5ca9b7ae237d59`
- 30,197 rows per side.

Actual Git tree and fetched file contents:
- Bid: `data/xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv`
- Ask: `data/xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv`
- Each file is 977 bytes and contains 20 data rows plus a header.
- Both files have the same Git blob SHA: `40f928e3519c00ce5f681063776de1c999601c55`; their fetched contents are identical.
- The rows cover only 2025-01-01 23:00:00Z through 2025-01-01 23:19:00Z.
- No January manifest or QC report exists beside these files.

Therefore the commit message's size, row-count, and distinct Bid/Ask hash claims are contradicted by the committed objects. These CSVs are samples/placeholders, not a valid monthly dataset.

## 2. Other branches

All 11 currently listed branches were inspected through their recursive Git trees.

- `main`, `research/pd00-foundation`, `research/setup-discovery-method`, and `freebuff/8cc4b82120b7321573b76be1` contain the same two 977-byte January sample files with the same blob SHA.
- `freebuff/xauusd-jan2025-persist-7650de4` contains January-named files under `data/raw/dukascopy/{bid,ask}/`, but each is only 9 bytes; the two files share the same blob SHA. Its two quality/manifest JSON files are also 9 bytes. These are not usable market data.
- `freebuff/8cc4b82120b7321573b76be1` does contain a separate March 2026 Bid/Ask month under `data/xauusd/2026/03/` (38,220 rows each, with a manifest and QC report). That is March 2026, not January 2025.
- The other inspected branches do not contain a full January 2025 CSV or a matching archive.

## 3. Actions artifacts and Releases

- The currently listed retrievable Actions artifact is `xauusd-sample-2025-01`, artifact ID `15954288810`, size 560 bytes, expiry 2026-12-12.
- Its ZIP was downloaded for inspection. It contains only `logs/download_xauusd.log` (1,450 bytes), not CSV data.
- The log records an empty-data response for the 2025-01-04 BID request and the same for ASK; the download/validation step failed. No CSV was uploaded in that artifact.
- Release `data-2026-03_2026-11` (ID `470730541`) has no assets.

## 4. Root causes

### A. Two incompatible storage layouts

The extraction script and Actions workflows use the working area:
`data/raw/dukascopy/{bid,ask}/`

The committed month archive uses:
`data/xauusd/YYYY/MM/`

The repository's `.gitignore` excludes `data/raw/` and `data/processed/`, but not `data/xauusd/`. Consequently, files manually written to the archive path can be committed even when they are only small test samples.

### B. Actions artifacts are temporary, not persistent archive storage

The sample workflow uploads its output as a GitHub Actions artifact with 7-day retention. It does not commit the data into the repository. The inspected January sample run failed and its artifact contains only a log.

### C. The repository policy conflicts with the intended archive

`docs/DATA_POLICY.md` and `docs/FREEBUFF_EXECUTION.md` say not to commit large raw candle data to GitHub. Meanwhile, the user-facing archive structure and the March 2026 branch use `data/xauusd/YYYY/MM/` for committed monthly data. A single explicit policy and a promotion step are needed.

## 5. Safe correction in this branch

- Added `STATUS.json` beside the January files marking them `INVALID_SAMPLE_DO_NOT_USE`.
- Existing CSVs were preserved unchanged for audit; no deletion or replacement was attempted.
- No download or extraction was started.
- This branch does not merge into `main`.

## 6. What remains necessary to restore January 2025

The earlier Freebuff recovery report records a local January source pair of 1,747,287 and 1,747,165 bytes, 30,197 rows each, with the two SHA-256 values quoted above. Those source files are not present in the inspected GitHub branches, the current Actions artifact, or the Release assets.

If that earlier Freebuff workspace or its 12.3 MB bundle can be restored, its files should be checked against the quoted SHA-256 values and then promoted into the canonical archive path. Otherwise, a new January extraction would be required — but that is a separate action and has not been authorized or performed here.

## 7. Recommended repository design

Before the next extraction:
1. Declare `data/xauusd/YYYY/MM/` as the canonical durable monthly archive, if GitHub is to hold the raw monthly CSVs.
2. Keep `data/raw/dukascopy/` as temporary working/cache space only.
3. Add a validated promotion step from working files to the archive. It must verify distinct Bid/Ask content, row counts, file sizes, SHA-256, timestamps, and manifest consistency before commit.
4. Make the workflow use `contents: write` only for that explicit promotion step, and commit to a dedicated data branch or PR — not directly to `main`.
5. Do not mark a month complete merely because files exist or because a workflow artifact uploaded. Require the manifest and independent QC checks.

No workflow was dispatched, no new data was downloaded, and no existing data file was changed during this audit.
