# XAUUSD September 2026 session-only research QC

<badge>QC_PASSED</badge>

## Result

The separate September research archive was built from the existing immutable raw Release, re-downloaded from GitHub, and independently verified against the restored raw Bid/Ask source files.

- Expected session minutes: **30,120**
- Research rows: **30,120 Bid + 30,120 Ask**
- Missing expected session minutes: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session Ask-minus-Bid spread rows: **0**
- Research eligibility: **true**

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session rows | Flat zero-volume rows excluded | Non-flat/positive-volume rows excluded | Research rows |
|---|---:|---:|---:|---:|---:|
| Bid | 36,720 | 6,600 | 6,511 | 89 | 30,120 |
| Ask | 36,720 | 6,600 | 6,511 | 89 | 30,120 |

- Raw Bid SHA-256: `0ada33adc29887108a3e7360e61fa1045584829d1e42a811ae85aa23064a5f71`
- Raw Ask SHA-256: `ea612b24c59d1ef3f820e6904b2f5896178b763574f119cfdf83831dba6dae5e`
- Derived Bid SHA-256: `5fac0bf2b1279764cae7361fa589453e0657395cffbde8f3a64342bc2d2b079f`
- Derived Ask SHA-256: `26810dbf11d9c1a09cb9562c379e7acfa307fdbc07867eeca98d2fd285231327`

The 89 out-of-session non-flat/positive-volume rows per side were excluded only from the separate research dataset. The raw Release remains unchanged and separately stored.

## Published artifacts

- Raw Release: `xauusd-data-2026-09-2026-09-01-2026-10-01-v1`
- Research Release: `xauusd-research-session-2026-09-v1`
- Research asset: `xauusd-2026-09-session-research.tar.gz`
- Research asset SHA-256: `3214fed7ecb584852a0798b51f9394c05e89483f770da31fcf4ea8e99b0be1ac`

No missing prices or timestamps were synthesized, interpolated, or filled.
