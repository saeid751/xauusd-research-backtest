# XAUUSD June 2026 session-only research QC

**QC_PASSED**

The separate June research archive was built from the existing immutable raw Release, re-downloaded from GitHub, and verified against the raw Bid/Ask source hashes using the corrected official Dukascopy 2026 calendar.

- Expected session minutes: **30,119**
- Research rows: **30,119 Bid + 30,119 Ask**
- Missing expected session minutes under the corrected provider schedule: **0**
- Bid/Ask timestamp alignment: **100%**
- Negative in-session spread rows: **0**
- Research eligibility: **true**

The previous readiness report identified 2026-06-19 16:59 UTC as missing under the older generic holiday proxy. Dukascopy's official break API records the Juneteenth break beginning at 16:59:59 UTC, so the 16:59 M1 interval intersects the break and is correctly excluded from expected open minutes. No data was fabricated or filled.

## Source-to-derived lineage

| Side | Raw rows | Excluded out-of-session rows | Flat zero-volume rows excluded | Non-flat/positive-volume rows excluded | Research rows |
|---|---:|---:|---:|---:|---:|
| Bid | 36,479 | 6,360 | 6,360 | 0 | 30,119 |
| Ask | 36,479 | 6,360 | 6,360 | 0 | 30,119 |

- Raw Bid SHA-256: `4b0221ed79424227e3206e1a3a33470b652dcc2c6db355a8debcdf6db9e856e8`
- Raw Ask SHA-256: `0d039c918867519fc461ace3523db717b58b3951d2be0e01264897e741e8f406`
- Derived Bid SHA-256: `03ce0ce5616e6e1cb349dee059d8e160095987ab190e0421096b6f4d27c23370`
- Derived Ask SHA-256: `3b25975064f2b5741ebc1fa5c8a6bc3555e23e2415d3f7720002c5233b57b7b4`

## Published research Release

- Tag: `xauusd-research-session-2026-06-v1`
- Asset: `xauusd-2026-06-session-research.tar.gz`
- Asset SHA-256: `7674fe1d9d4252e3fb3ed6cf01226e2a7fa0a6d36621948038b25fbb7a7e84d0`

The raw Release remains immutable. The previous missing-minute report is superseded by the official provider break schedule and this successful strict QC.
