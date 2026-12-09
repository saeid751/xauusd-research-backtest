# XAUUSD July 2026 session-only research QC

**QC_PASSED**

The July research archive was built from the immutable raw v1 Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **31,379**
- Research rows: **31,379 Bid + 31,379 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

The previous readiness audit marked 2026-07-03 16:59 UTC missing under the older generic holiday proxy. Dukascopy's official break record starts at 16:59:59 UTC (12:59:59 EDT), so the 16:59 M1 interval intersects the break and is correctly excluded from expected open minutes. No price or timestamp was filled.

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session flat rows | Excluded non-flat/positive-volume rows | Research rows |
|---|---:|---:|---:|---:|
| Bid | 37,739 | 6,360 | 0 | 31,379 |
| Ask | 37,739 | 6,360 | 0 | 31,379 |

- Raw Bid SHA-256: `7846a2b52d13db685331341c8b21c84c446cee71a581c12d09044d09efb2ce4b`
- Raw Ask SHA-256: `72c751ad61dd874ba44405d251f14bea9ab788660de9c17740f5bed58b832c43`
- Derived Bid SHA-256: `4a511f478cb651cf38bb6783881cb90c8da78d2fccda333ca614d780a7f79b0a`
- Derived Ask SHA-256: `5554e60d5af8b22600382ca50c440f0bb6756735a0fa4d28b8bf6c19744b36fc`

## Published artifact

- Tag: `xauusd-research-session-2026-07-v1`
- Asset: `xauusd-2026-07-session-research.tar.gz`
- Asset SHA-256: `d735f6fb261b2f9ae176e9fc4fc4a548f2b5e67c72db3b13b976110965424628`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`

Raw v1 remains immutable. The prior one-minute readiness warning is superseded by the provider-exact break schedule and this successful strict QC.
