# XAUUSD May 2026 session-only research QC — v2

**QC_PASSED — supersedes the earlier v1 research archive.**

The corrected session-only dataset was built from the immutable May raw Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **28,829**
- Research rows: **28,829 Bid + 28,829 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

The prior v1 calendar incorrectly treated 13:00–14:28 New York time on Memorial Day as closed. Dukascopy's official break record starts at 18:29:59 UTC (14:29:59 EDT), so those 89 rows per side are valid in-session data and are retained in v2. Only actual out-of-session flat zero-volume rows are excluded.

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session flat rows | Excluded non-flat/positive-volume rows | Research rows |
|---|---:|---:|---:|---:|
| Bid | 36,540 | 7,711 | 0 | 28,829 |
| Ask | 36,540 | 7,711 | 0 | 28,829 |

- Raw Bid SHA-256: `3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a`
- Raw Ask SHA-256: `692a98a00652feaaa1b76114d56b7ab8b411bdca33890f1106465fd10d5a61f2`
- Derived Bid SHA-256: `a99158ef09ce2d402a95158b684379982b326380100ed346053ecb0f9db4d81b`
- Derived Ask SHA-256: `15fc67c15686545cbd4d1abba4260d75edb4f8a9a8b4bd4d23eea789a72991a9`

## Published artifact

- Tag: `xauusd-research-session-2026-05-v2`
- Asset: `xauusd-2026-05-session-research-v2.tar.gz`
- Asset SHA-256: `89657dc20fdc7a5ec0aa99bb0eaba128a64f3feb2002ac26fbe3d4715b754b38`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`

Raw v1 remains immutable. The earlier research v1 is superseded and must not be used for testing.
