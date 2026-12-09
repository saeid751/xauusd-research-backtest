# XAUUSD July 2026 strict research readiness

**Disposition:** raw archive is preserved and verified, but the month is **not strictly research-ready**.

- Expected session minutes: 31,380
- Bid/Ask timestamps: exactly aligned
- Missing expected session minute on both sides: **2026-07-03 16:59:00 UTC**
- Raw Bid rows: 37,739; SHA-256: `7846a2b52d13db685331341c8b21c84c446cee71a581c12d09044d09efb2ce4b`
- Raw Ask rows: 37,739; SHA-256: `72c751ad61dd874ba44405d251f14bea9ab788660de9c17740f5bed58b832c43`
- Out-of-session flat zero-volume rows: 6,360 per side
- Out-of-session non-flat/positive-volume exceptions: 0 per side
- Negative spread rows: 0
- Strict readiness: `false`

The missing minute is present in neither Bid nor Ask. The raw Release is immutable and unchanged. No price or timestamp has been synthesized, interpolated, or filled. A separate, targeted source check is required before this month can pass the strict session-only research builder.
