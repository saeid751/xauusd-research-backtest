# XAUUSD October 2026 session-only research QC

**QC_PASSED**

The October research archive was built from the corrected immutable raw v2 Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **30,240**
- Research rows: **30,240 Bid + 30,240 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

The last observed raw timestamp is 2026-10-30 20:59 UTC on both sides. October 31, 2026 is Saturday; the month-end boundary is therefore expected and is not a missing trading session.

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session flat rows | Excluded non-flat/positive-volume rows | Research rows |
|---|---:|---:|---:|---:|
| Bid | 36,540 | 6,300 | 0 | 30,240 |
| Ask | 36,540 | 6,300 | 0 | 30,240 |

- Raw Bid SHA-256: `4970b66773258849efd503d37d4426bad0f7a65989d0524ded0840cae56e1719`
- Raw Ask SHA-256: `de819bf3b000a82bf4781da8bd5088fad64a3322ffe6e3ae0ba26a967eccf39e`
- Derived Bid SHA-256: `0a58063beacca0a702ea4b4d3a3a1b99bbfb7eace824c41d20b318d47ddc258f`
- Derived Ask SHA-256: `98899c4875bf041647dcf7d50fe03f44f277c09d9b4cad929ab0b8e59a8eb729`

## Published artifacts

- Raw Release: `xauusd-data-2026-10-2026-10-01-2026-11-01-v2`
- Research Release: `xauusd-research-session-2026-10-v1`
- Research asset: `xauusd-2026-10-session-research.tar.gz`
- Research asset SHA-256: `db6519fe015a3f3dc58a1434eb476ef1df83645b02eea60722e1f0698840d4f5`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`

No prices or timestamps were synthesized. Out-of-session flat placeholders were excluded only from the derived research archive.
