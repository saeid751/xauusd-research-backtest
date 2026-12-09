# XAUUSD August 2026 session-only research QC

**QC_PASSED**

The August research archive was built from the corrected immutable raw v2 Release, re-downloaded from GitHub, and verified against both raw source files using the official Dukascopy XAU/USD 2026 break calendar.

- Expected session minutes: **29,100**
- Research rows: **29,100 Bid + 29,100 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session flat rows | Excluded non-flat/positive-volume rows | Research rows |
|---|---:|---:|---:|---:|
| Bid | 36,720 | 7,620 | 0 | 29,100 |
| Ask | 36,720 | 7,620 | 0 | 29,100 |

- Raw Bid SHA-256: `74ce60177795a1c9654daa1c99b6e31409f4e334e1cceed54c3da6cdec62ee39`
- Raw Ask SHA-256: `58074b6b004dcff9b0550904b93f5469099389b6f245b0c265bda78e42ebf100`
- Derived Bid SHA-256: `741d6b8b6dd0296332e29a9ef95c9a820a39ce11864f15e1c094a35ba493acb9`
- Derived Ask SHA-256: `9bfe7631388c76bc5aaa26f66359ea6156d1a6ea6b7a54584801565f86adc550`

## Published artifacts

- Raw Release: `xauusd-data-2026-08-2026-08-01-2026-09-01-v2`
- Research Release: `xauusd-research-session-2026-08-v1`
- Research asset: `xauusd-2026-08-session-research.tar.gz`
- Research asset SHA-256: `46b1742130fdbe785f69fda2c9ab0125124d493e80a64ae2b83350e668482df7`
- Calendar: `dukascopy_xauusd_breaks_2026_v1`

The raw archive remains immutable. Out-of-session flat placeholders are excluded only from the derived research archive; no prices or timestamps were synthesized.
