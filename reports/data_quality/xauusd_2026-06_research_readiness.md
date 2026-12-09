# XAUUSD June 2026 strict research readiness

**Disposition:** the immutable raw archive is preserved and verified, but June 2026 is **not strictly research-ready** under the exact expected-session-minute rule.

- Expected session minutes: 30,120
- Bid/Ask timestamps: exactly aligned
- Missing expected session minute on both sides: **2026-06-19 16:59:00 UTC**
- Raw Bid rows: 36,479; SHA-256: `4b0221ed79424227e3206e1a3a33470b652dcc2c6db355a8debcdf6db9e856e8`
- Raw Ask rows: 36,479; SHA-256: `0d039c918867519fc461ace3523db717b58b3951d2be0e01264897e741e8f406`
- Out-of-session rows: 6,360 flat zero-volume rows per side
- Out-of-session non-flat/positive-volume exceptions: 0 per side
- Negative spread rows: 0
- Strict readiness: `false`

## Independent source check

The missing date was requested independently from Dukascopy for 2026-06-19 only, Bid and Ask, M1, UTC. The independent one-day response contained 1,019 rows per side and also omitted 2026-06-19 16:59:00 UTC. The final observed rows around the boundary were 16:57 and 16:58 UTC.

This makes a transient error in the monthly extraction less likely. The provider's accessible public schedule does not establish the exact XAUUSD minute boundary for this holiday, so the session calendar has not been relaxed or changed. The missing minute remains a documented blocker until authoritative schedule evidence supports a calendar adjustment.

The raw Release remains immutable. No missing price or timestamp has been synthesized, interpolated, filled, or inserted. The targeted one-day files were temporary runner data only and were not added to the canonical raw archive.
