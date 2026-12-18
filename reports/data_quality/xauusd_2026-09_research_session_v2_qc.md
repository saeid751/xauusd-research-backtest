# XAUUSD September 2026 session-only research QC — v2

**QC_PASSED — supersedes the earlier v1 research archive.**

The corrected September research archive was built from the immutable raw v1 Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **30,209**
- Research rows: **30,209 Bid + 30,209 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

The prior v1 calendar incorrectly treated 13:00–14:28 New York time on Labor Day as closed. Dukascopy's official break record starts at 18:29:59 UTC (14:29:59 EDT), so those 89 rows per side are valid in-session data and are retained in v2. Only actual out-of-session flat zero-volume rows are excluded.

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session flat rows | Excluded non-flat/positive-volume rows | Research rows |
|---|---:|---:|---:|---:|
| Bid | 36,720 | 6,511 | 0 | 30,209 |
| Ask | 36,720 | 6,511 | 0 | 30,209 |

- Raw Bid SHA-256: `0ada33adc29887108a3e7360e61fa1045584829d1e42a811ae85aa23064a5f71`
- Raw Ask SHA-256: `ea612b24c59d1ef3f820e6904b2f5896178b763574f119cfdf83831dba6dae5e`
- Derived Bid SHA-256: `03897aa063645d86012c1a5825395e2a217c51f93fd896773605cc9cff27502e`
- Derived Ask SHA-256: `e5d16e0cee710632ff578b2ca725d59d1e5ee925ea46c5002f8b8977e6c2cbad`

## Published artifact

- Tag: `xauusd-research-session-2026-09-v2`
- Asset: `xauusd-2026-09-session-research-v2.tar.gz`
- Asset SHA-256: `4f2799367803aec7fe385a9da9192a495e7a0a9a49cc149e31cffd395cf53043`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`

Raw v1 remains immutable. The earlier research v1 is superseded and must not be used for testing.
