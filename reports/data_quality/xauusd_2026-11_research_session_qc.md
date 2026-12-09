# XAUUSD November 2026 session-only research QC

**QC_PASSED**

The November research archive was built from the corrected immutable raw v2 Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **28,753**
- Research rows: **28,753 Bid + 28,753 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

## Provider-boundary partial M1 rows

Two source rows per side are timestamped at 2026-11-26 19:29 UTC and 2026-11-27 19:44 UTC. Dukascopy's official break records start at 19:29:59 and 19:44:59 UTC. Each source bar intersects a closed interval during its final second.

These two rows are:
- Preserved byte-for-byte in the raw archive.
- Counted as `provider_boundary_partial_m1_rows=2` per side.
- Excluded from the session-only research dataset.
- Not treated as unexplained out-of-session exceptions.

## Source-to-derived lineage

| Side | Raw rows | Flat zero-volume rows excluded | Boundary partial M1 rows excluded | Other non-flat/positive-volume exceptions | Research rows |
|---|---:|---:|---:|---:|---:|
| Bid | 36,825 | 8,070 | 2 | 0 | 28,753 |
| Ask | 36,825 | 8,070 | 2 | 0 | 28,753 |

- Raw Bid SHA-256: `bbc9891e5bf5412eb87fcc000fe6de98ce5411075d85c07bf7021154698e5c3e`
- Raw Ask SHA-256: `43aea8cadbbb0a931e4db6bdb963e1c92d30a7131b5b3ba766354ff54a3811c3`
- Derived Bid SHA-256: `08f72befaa9f1e100af22ab89c92936e5af6a4dc5a31d696c7ee627b48a0383e`
- Derived Ask SHA-256: `2396a5ec3ca9e9e24240e2ad32c1680386280374d4cc59f50c60c51274bc4c7b`

## Published artifacts

- Raw Release: `xauusd-data-2026-11-2026-11-01-2026-12-01-v2`
- Research Release: `xauusd-research-session-2026-11-v1`
- Research asset: `xauusd-2026-11-session-research.tar.gz`
- Research asset SHA-256: `7716d895bd7ec9b717726bf04319fa27bf5648802e344b79b7926b846fa66382`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`
- Boundary policy: `minute_interval_overlap_v1`

The raw v1 archive remains immutable. No prices or timestamps were synthesized.
