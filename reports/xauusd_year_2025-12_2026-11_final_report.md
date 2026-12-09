# XAUUSD one-year mission — final report

Range: **2025-12-01T00:00Z .. 2026-12-01T00:00Z** (12 monthly partitions, end exclusive).
Branch: `research/xauusd-year-2025-12_2026-11-full`. `main` was not changed and no PR was merged.

Status: **SUCCESS** (`QC_PASSED`, full run green in GitHub Actions)

## 1. Raw archive (Bid and Ask)

12 of 12 months have an immutable raw Release with both sides and a manifest:

| Month | Raw Release |
|---|---|
| 2025-12 | `xauusd-data-2025-12-2025-12-01-2026-01-01-v2` (existing) |
| 2026-01 | `xauusd-data-2026-01-2026-01-01-2026-02-01-v1` (extracted in this run) |
| 2026-02 | `xauusd-data-2026-02-2026-02-01-2026-03-01-v1` (extracted in this run) |
| 2026-03 | `xauusd-data-2026-03-...-v1` (existing) |
| 2026-04 | `xauusd-data-2026-04-...-v1` (existing) |
| 2026-05 .. 2026-11 | `xauusd-data-<month>-...-v2` (existing) |

No raw Release was deleted, edited or overwritten. The two empty `-v2` Releases for 2026-01 and 2026-02 (created by an earlier failed attempt, no asset) were left untouched; the verified `-v1` Releases are used instead and are recorded in the lineage index.

## 2. Session-only research datasets

12 of 12 monthly session-only datasets exist, each verified against the current DST-aware provider break calendar (`dukascopy_xauusd_breaks_2026.json`, plus the documented 2025-12 Christmas Eve closure):

- 2025-12: `xauusd-research-session-2025-12` (rebuilt and republished in this run; the older `-v2` does not match the corrected calendar and was not overwritten)
- 2026-01 .. 2026-11: `xauusd-research-session-<month>-v2`

Per-month rows: 31,183 / 28,829 / 27,449 / 30,480 / 28,979 / 28,829 / 30,119 / 31,379 / 29,100 / 30,209 / 30,240 / 28,753.
Every month passed `expected_session_minutes == bid_rows == ask_rows` with 100% Bid/Ask timestamp alignment and 0 negative in-session spreads.

## 3. Timeframes M1–W1

Built from session-only M1, Bid and Ask, with `source_m1_count`, `expected_m1_count` and `is_complete` on every bar, and no forward-fill or synthetic candles:

| TF | Bars (Bid) | Complete | Sampled cross-check |
|---|---:|---:|---:|
| M1 | 355,549 | 355,549 | all bars, 0 mismatches |
| M5 | 71,112 | 71,112 | 200 bars, 0 mismatches |
| M15 | 23,704 | 23,704 | 200 bars, 0 mismatches |
| H1 | 5,929 | 5,929 | 200 bars, 0 mismatches |
| H4 | 1,603 | 1,603 | 200 bars, 0 mismatches |
| D1 | 312 | 312 | 200 bars, 0 mismatches |
| W1 | 53 | 53 | 53 bars, 0 mismatches |

## 4. Yearly bundle

- Release: `xauusd-year-2025-12_2026-12-v1`
- Asset: `xauusd-year-2025-12_2026-12-research.tar.gz`, 22,391,392 bytes
- SHA-256 / GitHub digest: `90699ac43ec3d189a27e5a37269c9aed852d9978d4a22cc5024d602a45593a34`
- Re-downloaded from GitHub and verified: 14 parquet files, member hashes and asset digest match
- Lineage index committed at `data/xauusd/yearly/2025-12_2026-11.json`
- QC: `reports/data_quality/xauusd_year_2025-12_2026-12_qc.md` and `.json`

## 5. Code, tests and reproducibility

- `scripts/build_xauusd_yearly_research.py` — restore/extract raw, verify session, join 12 months, resample M1–W1, package, publish, re-verify
- `scripts/fetch_dukascopy_breaks.py` — provider break calendar refresh (non-fatal)
- `market_sessions.py` — multi-file break calendar loading and provider-year scope
- `.github/workflows/xauusd-yearly-research.yml` — dispatchable end-to-end run
- Tests: 90 unittest cases pass (`python -m unittest discover -s tests -p 'test_*.py'`)

## 6. Known limits and honest notes

- The Dukascopy breaks API (`freeserv.dukascopy.com`) returns HTTP 429 from CI and the local sandbox. The 2026 calendar is the committed, API-derived file; the 2025-12 closure is feed-derived (exact absent minutes) and backed by Dukascopy's published 2025-12-19 Christmas closure notice. This is recorded in `dukascopy_xauusd_breaks_observed_2025-12.json` with provenance.
- The one-year Release tag keeps the end month in its name (`..._2026-12-v1`), matching the pipeline convention; the actual data ends at 2026-12-01T00:00Z exclusive.
- Two empty raw `-v2` Releases for 2026-01/02 remain in the repository history. They hold no assets and are not used.
