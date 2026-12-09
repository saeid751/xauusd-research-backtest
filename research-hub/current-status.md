# XAUUSD Current Data and Verification Status

**Snapshot date:** 2026-12-09  
**Evidence origin:** GitHub Actions runs, immutable GitHub Releases, re-downloaded release assets, machine-readable QC manifests, and regression tests on the working branch. This snapshot distinguishes the verified monthly scope from the still-incomplete full historical archive.

## Overall status

- XAUUSD remains the reference market.
- The full historical archive is still `DATA_PARTIAL`, not `DATA_AUDITED`.
- Seven monthly raw archives covering **2026-05 through 2026-11** have corrected v2 Releases. All seven are `STRICT_READY` and were re-downloaded and verified after publication.
- Seven separate session-only research Releases for those same months have passed strict QC and are research-eligible.
- No strategy profitability backtest has been run or validated. Strategy specification and backtest-engine preparation may proceed in parallel, but profitability claims remain blocked until the full historical coverage and raw archive audit pass.
- No new raw CSV was overwritten or edited. The v2 raw archives were repackaged from existing v1 raw CSVs, except October and November where the initial v1 monthly archives were first acquired because no existing Release was present.
- Main branch remains unchanged. PR #14 is open and Draft; no merge was performed.

## Verified monthly raw archives

All counts below are per side (Bid and Ask). Exact asset sizes, SHA-256 digests, and Release tags are recorded in [the raw archive v2 audit report](../reports/data_quality/xauusd_2026_raw_archive_v2_repackaging.md) and its JSON companion.

| Month | Raw Bid rows | Raw Ask rows | Expected session minutes | Missing expected minutes | Boundary partial M1 rows per side | Other non-flat out-of-session exceptions | Raw v2 status |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026-05 | 36,540 | 36,540 | 28,829 | 0 | 0 | 0 | STRICT_READY |
| 2026-06 | 36,479 | 36,479 | 30,119 | 0 | 0 | 0 | STRICT_READY |
| 2026-07 | 37,739 | 37,739 | 31,379 | 0 | 0 | 0 | STRICT_READY |
| 2026-08 | 36,720 | 36,720 | 29,100 | 0 | 0 | 0 | STRICT_READY |
| 2026-09 | 36,720 | 36,720 | 30,209 | 0 | 0 | 0 | STRICT_READY |
| 2026-10 | 36,540 | 36,540 | 30,240 | 0 | 0 | 0 | STRICT_READY |
| 2026-11 | 36,825 | 36,825 | 28,753 | 0 | 2 | 0 | STRICT_READY |

The raw v2 workflow completed successfully, including re-download and verification of all published assets. v1 Releases remain immutable.

## Verified session-only research datasets

| Month | Research Release | Research rows per side | QC |
|---|---|---:|---|
| 2026-05 | `xauusd-research-session-2026-05-v2` | 28,829 | QC_PASSED |
| 2026-06 | `xauusd-research-session-2026-06-v1` | 30,119 | QC_PASSED |
| 2026-07 | `xauusd-research-session-2026-07-v1` | 31,379 | QC_PASSED |
| 2026-08 | `xauusd-research-session-2026-08-v1` | 29,100 | QC_PASSED |
| 2026-09 | `xauusd-research-session-2026-09-v2` | 30,209 | QC_PASSED |
| 2026-10 | `xauusd-research-session-2026-10-v1` | 30,240 | QC_PASSED |
| 2026-11 | `xauusd-research-session-2026-11-v1` | 28,753 | QC_PASSED |

Every derived Release was independently re-downloaded and verified against its source Bid/Ask hashes. Bid/Ask timestamps align exactly; no expected session minute is missing; no negative in-session spread was found.

## Session-calendar correction and boundary policy

The archived 2026 calendar is [Dukascopy official XAU/USD Trading Breaks schedule](../data/calendar/dukascopy_xauusd_breaks_2026.json), instrument ID 2482, with version `dukascopy_xauusd_breaks_2026_v1`. The M1 boundary policy is `minute_interval_overlap_v1`: a minute is not an expected full session minute if its 60-second interval intersects a provider break.

Important corrections:
- Memorial Day (2026-05-25) and Labor Day (2026-09-07) breaks start at 18:29:59 UTC. The 13:00–14:28 New York bars are in-session; the 14:29 M1 slot intersects the break.
- Juneteenth (2026-06-19) and Independence Day observed (2026-07-03) breaks start at 16:59:59 UTC. The 16:59 M1 slot intersects the break and is not an expected open minute.
- November contains two source rows per side at 2026-11-26 19:29 UTC and 2026-11-27 19:44 UTC. These are partial M1 bars intersecting provider breaks beginning at 19:29:59 and 19:44:59 UTC. They remain in raw, are separately counted as boundary partials, and are excluded from the session-only research data.

The earlier May and September research v1 datasets are superseded. The earlier June and July missing-minute readiness reports are also superseded. See the per-month QC reports under `reports/data_quality/`.

## Code and test evidence

- Calendar source: `data/calendar/dukascopy_xauusd_breaks_2026.json`.
- Session logic: `market_sessions.py`.
- Raw package QC: `scripts/package_xauusd_month.py`.
- Session-only builder: `scripts/build_xauusd_research_session_dataset.py`.
- Regression run: GitHub Actions run `48252255966` — **76 tests passed on Python 3.11 and 76 on Python 3.12**.
- Workflow YAML validation: passed.
- Final monthly repair workflows for May through November completed successfully.
- Non-blocking NumPy/Node deprecation warnings remain in CI; they did not cause test failures.

## Remaining full-history limitations

The seven monthly Releases above do **not** prove that the complete multi-year archive is present. The older full-archive row counts and coverage summaries remain reported values pending a reproducible full-workspace audit.

- `scripts/audit_raw_m1_archive.py` has not yet been run against the complete actual workspace archive in this workstream.
- Full historical coverage across the required development, validation, and lockbox windows is not yet demonstrated by these seven monthly Releases.
- Higher-timeframe builds still need full source-to-derived reconciliation for the complete historical range.
- No strategy/backtest engine or profitability experiment has yet been validated in this repository.

## Next gates

1. Audit the complete existing raw M1 archive in one read-only run; preserve hashes, duplicate groups, Bid/Ask Anti-Join, invalid OHLC, and unclassified gaps.
2. Reconcile required historical date coverage and identify missing source windows without re-downloading existing data.
3. Audit M5/M15/H1/H4/D1/W1 construction against raw M1, including partial bars and session boundaries.
4. In parallel, formalize deterministic baseline and ICT signal specifications and implement a reproducible backtest engine with unit tests.
5. Run profitability and out-of-sample experiments only after the full required data range is audited.

## Status

- Full historical archive: `DATA_PARTIAL`.
- Monthly 2026-05 through 2026-11 raw archives: `STRICT_READY`.
- Monthly session-only research datasets 2026-05 through 2026-11: `RESEARCH_READY`.
- Strategy profitability: `NOT_RUN`.
- Strategy validation: none; no strategy is marked `VALIDATED`.
