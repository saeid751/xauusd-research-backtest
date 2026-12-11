# XAUUSD full-history MTF build audit (2003-05 to 2026-11)

**Audit date:** 2026-12-12  
**Branch:** `research/xauusd-backtest-ready-audit-2026-12-11`  
**Kaggle kernel:** [XAUUSD MTF full-history calendar-corrected rebuild](https://www.kaggle.com/code/kbpl751/xauusd-mtf-full-history-calendar-fix-v2)  
**Input dataset:** `kbpl751/xauusd-historical-archive-20261210`

## Result

Kaggle kernel session completed. The derived output inventory and manifest reconciliation passed, with incomplete bars explicitly retained and marked. The correct build status is **`PASS_WITH_INCOMPLETE_BARS`**, not an unconditional full-data PASS.

- 283 full source months: May 2003–November 2026.
- 566 raw M1 source files (Bid/Ask); raw-source verification: **566/566 PASS**.
- 3,976 Kaggle kernel output artifacts across 40 paginated output pages.
- 3,964 derived Parquet files:
  - M5: 566 (283 months × Bid/Ask)
  - M15: 566
  - H1: 566
  - H4: 566
  - D1: 566
  - MN1: 566
  - W1: 568 (284 month labels × Bid/Ask, including the April 2003 boundary pair)

## Bar counts and eligibility

| Timeframe | Rows | Complete | Incomplete (flagged) |
|---|---:|---:|---:|
| M5 | 3,354,384 | 3,350,352 | 4,032 |
| M15 | 1,118,128 | 1,116,048 | 2,080 |
| H1 | 279,574 | 278,160 | 1,414 |
| H4 | 75,694 | 74,388 | 1,306 |
| D1 | 14,696 | 13,434 | 1,262 |
| MN1 | 566 | 316 | 250 |
| W1 | 2,464 | 1,810 | 654 |
| **Total** | **4,845,506** | **4,834,508** | **10,998** |

Complete-bar ratio: **0.997730268** (99.773%).

The manifest's eligibility policy is explicit: only `is_complete=true` bars may be used for indicators, signals, entries, or exits. Incomplete rows are diagnostic only. No forward-fill or synthetic bars are created. The April 2003 W1 boundary pair contains one incomplete row per side and zero complete rows; it is not eligible for research signals.

## Integrity and provenance

- Output filename coverage exactly matches the 3,964 manifest entries.
- Per-file metadata checks: **0 discrepancies** for filename pattern, positive byte size, SHA-256 format, and `rows = complete_bars + incomplete_bars`.
- The six month-local timeframes also reconcile source M1 counts to the raw manifest's in-session counts. W1 is cross-month (W-MON anchored), so it is validated by its manifest/file metadata and coverage rather than compared to a single calendar month's source count.
- Raw source manifest SHA-256: `931116e97e9efc6c051fcafdc77d02f51850ef7571fe09950d5e0fae023f430c`
- Derived MTF manifest SHA-256: `222e4a0730e4b5bd87e11b62443e75d88f291bc232d0ec22693c81cf58035baa54`
- MTF summary SHA-256: `2cafc8aaeaedecb2fe96d2a5350136c2aab8516101b4e27e7a28482c7095474b`
- Kaggle summary records the derived archive as 155,386,417 bytes, SHA-256 `f394ea17f50d95a1117d3f52800ef9d274a64cfd54680d7ae608784b83e6125b`. The 155 MB archive was not downloaded; this hash/size is the kernel-generated summary record.
- Builder source SHA-256: `32d231ad3f568f92f77c89881899d77b3c5b1b7370245a4793396f7ef8c29402`
- Calendar source hashes:
  - `dukascopy_xauusd_breaks_2016-12_2026-11.json`: `49500fb18d562171c397e7bc9e3fbdc9f20902d00762a01f49457c89127c44ee`
  - `dukascopy_xauusd_breaks_2017_manual.json`: `b1f89db01d2b404d2365a652b1daaf37f7baf9a471f91f3bccff3598af36d67d`
  - `xauusd_documented_overrides.json`: `af393c45605b8730bfd885fc7ea0a347677e17b0bc9a22fdd0976630295d2cde`

## Documented closure windows

Four calendar override windows were audited; each has zero expected-open minutes and Bid/Ask timestamp parity.

- 2012 closure: 28 raw Bid and 28 raw Ask prints fall inside the closed window.
- 2013 closure: 0 raw prints on either side.
- 2015 closure: 1 raw Bid and 1 raw Ask print inside the closed window.
- 2016 closure: 0 raw prints on either side.

The non-W1 source-count reconciliation confirms these closure-window raw prints are excluded from derived session-minute counts. Raw source files remain immutable.

## Expected-open minute count differences requiring classification

The M5 month-level reconciliation shows **9,444 unobserved expected-open M1 minutes across Bid and Ask combined** outside the partial first-month boundary (4,722 per side). These are calendar-based count differences; they are **not yet classified as true data gaps versus calendar-closure mismatches**.

The partial May 2003 month shows 3,443 per side because the raw archive begins on 2003-05-05, not May 1. Those pre-archive minutes are a coverage boundary, not evidence of missing rows inside the archive.

Largest non-boundary month differences, per side:

| Month | Minutes |
|---|---:|
| 2003-06 | 688 |
| 2003-07 | 597 |
| 2003-08 | 560 |
| 2014-12 | 315 |
| 2013-11 | 197 |
| 2004-06 | 141 |
| 2013-12 | 120 |
| 2014-08 | 120 |
| 2015-06 | 120 |
| 2004-10 | 114 |
| 2003-12 | 105 |
| 2005-03 | 104 |
| 2004-01 | 92 |
| 2004-12 | 73 |

The ICT runner's full-history gap audit has been corrected to clamp its start to the first observed M1 timestamp (2003-05-05), retain the exclusive end boundary, and include `gap_report` classification for calendar closures versus `UNCLASSIFIED` gaps. All missing expected-open minutes remain quarantined; none are filled. This classification will be recorded by the full-history ICT run.

## Storage and next data-certification gate

The derived Parquet archive remains in Kaggle kernel output and is reproducible from the raw archive. It was not downloaded or mirrored as a 155 MB GitHub binary. The raw archive and its source manifest remain the canonical stored input; this report records the derived output inventory and hashes.

**Current priority is data certification only. Strategy/ICT performance testing is deferred until the full-history chart data passes the data gate.**

The 9,444 expected-open M1 minute count differences outside the partial May-2003 boundary (4,722 per side) remain unresolved. They must be classified minute-by-minute as either (a) a documented/provider closure omitted from the session calendar or (b) a true missing source interval. No gap may be filled or silently removed. Only independently supported calendar corrections may change expected-open minutes; genuine source gaps require targeted recovery review or explicit quarantine.

A read-only raw-gap diagnostic was added to Deepnote block `09be114391c54d1e87967032b7e283a2` (version 23). It has **not executed**: Kaggle rejected the new batch with HTTP 409 because the maximum batch CPU session count (1) was already occupied. The ICT kernel status probe reported `RUNNING` with zero output files. A subsequent status-probe request encountered HTTP 429 rate limiting. No new MTF rebuild or raw-gap classification is claimed.

Next data-only sequence:
1. Release the occupied Kaggle batch session through a supported control path, then run the raw M1 gap diagnostic without re-downloading source data.
2. Reconcile all 9,444 missing expected-open minutes by month, side, timestamp and closure evidence.
3. Correct the session calendar only where provider/exchange evidence supports the exact interval; otherwise keep true gaps quarantined and determine whether a targeted source recovery is available.
4. Rebuild M5/M15/H1/H4/D1/W1/MN1 from the immutable canonical M1 archive, then verify every file hash, timestamp sequence, Bid/Ask parity, OHLCV geometry, expected-session coverage, and complete/incomplete classification.
5. Produce a final chart-readiness manifest that explicitly identifies eligible intervals and any quarantined intervals. Only after this passes may strategy tests resume.

This audit remains `PASS_WITH_INCOMPLETE_BARS`, not a final full-history data PASS.
