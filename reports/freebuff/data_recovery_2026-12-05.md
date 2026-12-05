# Data recovery report - 2026-12-05

- **Task/status:** `PARTIAL` - recovery, validation, July/October repair and the next month's extraction are done. The only blocker is uploading the bulk CSV data to GitHub (section 5).
- **Run time:** 2026-12-05, ~22:45-23:25 UTC
- **Environment:** Freebuff Cloud, Python 3.12.3, Node 24.22.1, dukascopy-node 1.52.0
- **main at review:** `e6d354a`

## 1) Recovered data

Source: previous workspace (`8c17.../.scratch/dukascopy-project`). **No file was re-downloaded.**
XAUUSD, **bid only**, **M1 + M5** (M5 from M1), **UTC**, timestamp = Unix epoch milliseconds.

| month | clean M1 | clean M5 | raw M1 | raw M5 | first UTC | last UTC |
|---|---:|---:|---:|---:|---|---|
| 2026-03 | 30,479 | 6,093 | 38,220 | 6,096 | 2026-03-01T23:00Z | 2026-03-31T23:59Z |
| 2026-04 | 28,979 | 5,794 | 35,279 | 5,796 | 2026-04-01T00:00Z | 2026-04-30T23:59Z |
| 2026-05 | 28,829 | 5,764 | 36,540 | 5,766 | 2026-05-01T00:00Z | 2026-05-31T23:59Z |
| 2026-06 | 30,119 | 6,023 | 36,479 | 6,024 | 2026-06-01T00:00Z | 2026-06-30T23:59Z |
| 2026-07 | 31,379 | 6,275 | 37,739 | 6,276 | 2026-07-01T00:00Z | 2026-07-31T20:59Z |
| 2026-08 | 29,100 | 5,820 | 36,720 | 5,820 | 2026-08-02T22:00Z | 2026-08-31T23:59Z |
| 2026-09 | 30,209 | 6,040 | 36,720 | 6,042 | 2026-09-01T00:00Z | 2026-09-30T23:59Z |
| 2026-10 | 30,240 | 6,048 | 36,540 | 6,048 | 2026-10-01T00:00Z | 2026-10-30T20:59Z |
| 2026-11 | 28,755 | 5,751 | 36,825 | 5,751 | 2026-11-01T23:00Z | 2026-11-30T23:59Z |

- Totals: clean M1 = **268,089**, clean M5 = **53,608**, raw M1 = **331,062**, raw M5 = **53,619**.
- Range: 2026-03-01T23:00Z .. 2026-11-30T23:59Z (9 continuous months), ~41 MB.
- **Ask is absent** from this set; the target architecture asks for Bid/Ask. D1/W1 are absent too.
- Independent validation: 0 duplicates, 0 NaN, 0 non-positive prices, 0 OHLC violations, fully ordered. M1->M5: **0 OHLC mismatches**, 0 M5 bars without a full 5-minute bucket.

## 2) The two problematic months

Evidence: `manifests/monthly/` has a `.sha256` for seven months but **not** for 2026-07 and 2026-10. Their audits also report positive `UNEXPECTED`.

- **2026-07**: last bar `2026-07-31T20:59:00Z` (Friday); cap `2026-08-01T00:00:00Z` (Saturday) -> **180 min** weekend closure. Audit `UNEXPECTED = 180`, `partial_bars = []`.
- **2026-10**: last bar `2026-10-30T20:59:00Z` (Friday); cap `2026-11-01T00:00:00Z` (Sunday) -> **1,620 min** (27 h) weekend closure. Audit `UNEXPECTED = 1620`, `partial_bars = []`.

Cause: the audit calendar did not mark the trailing Friday->month-cap window as a closed window; the month manifest was never generated. No candle is missing.

July M5 note: `2026-07-03T16:55:00Z` exists in raw M5 but not in clean M5 because it has only 4 M1 bars (16:59 absent); 6,275 = (31,379 - 4) / 5.

Repair: regenerate the missing manifests, reclassify the trailing closure, re-validate. `unexpected = 0` for both. **No re-download.**

## 3) Next cycle

- Recovered data ends 2026-11-30. Calendar 2027 has not started (today is 2026-12-05), so all 12 months are `PENDING_NO_DATA` (`data/xauusd/2027-plan.json`).
- 2026-12 was extracted with `scripts/monthly_extract.py` (resume + checkpoint + retry/backoff + validation): **M1 = 5,638**, **M5 = 1,126**, `2026-12-01T00:00Z` .. `2026-12-04T21:59Z`, 0 duplicates, 0 OHLC violations, `download_attempts = 1`.
- Second run: `RESUMED_SKIP` (no re-download). Empty-window test (1999-01): `FAILED` after 2 attempts, exit 2, **no empty CSV kept**.

## 4) GitHub evidence

- Commit `368027e2b5ab576944a06d4488c93930d2dbde77`: `data/xauusd/manifest.csv`, `data/xauusd/README.md`.
- Release `data-2026-03_2026-11` (id 470730541) created.
- Per-file SHA-256 (m1, m5, raw_m1, raw_m5, audit) is in `data/xauusd/manifest.csv`.

## 5) Blocker and next step

The GitHub integration accepts only inline content for file writes. Release-asset upload
rejected the local bundle:

```
Apollo files API ... 403: The file key does not belong to this project or session.
```

`git push` is unavailable (no credential/token in the environment), and Git LFS needs a
token. So the 41 MB of raw/clean CSVs are not in the repo; only metadata, manifests, hashes
and code.

Options (pick one):
1. Upload `xauusd-2026-03_2026-11.tar.gz` (11 MB, SHA-256 `866a067312f28328c4b57365d7cb9cd4ac2d0e4302e08a4edd41c8eee576eb52`) manually to the release.
2. Add a GitHub token with `contents:write` to project Secrets for `git push`/LFS.
3. Authorize the existing `xauusd-monthly-extraction.yml` workflow to produce data as **Artifacts** on GitHub runners.

Last successful step: 2026-12 extraction and validation, manifest generation, metadata commit.
