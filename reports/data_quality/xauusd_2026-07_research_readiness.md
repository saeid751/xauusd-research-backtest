# XAUUSD July 2026 strict research readiness

**Disposition:** raw archive is preserved and verified, but the month is **not strictly research-ready** under the project's exact expected-minute rule.

- Expected session minutes: 31,380
- Bid/Ask timestamps: exactly aligned
- Missing expected session minute on both sides: **2026-07-03 16:59:00 UTC**
- Raw Bid rows: 37,739; SHA-256: `7846a2b52d13db685331341c8b21c84c446cee71a581c12d09044d09efb2ce4b`
- Raw Ask rows: 37,739; SHA-256: `72c751ad61dd874ba44405d251f14bea9ab788660de9c17740f5bed58b832c43`
- Out-of-session flat zero-volume rows: 6,360 per side
- Out-of-session non-flat/positive-volume exceptions: 0 per side
- Negative spread rows: 0
- Strict readiness: `false`

## Independent source check

The exact missing date was re-requested from Dukascopy separately for one day only (2026-07-03), Bid and Ask, M1, UTC. The independent response contained 1,019 rows per side and **also omitted 2026-07-03 16:59:00 UTC**. The final rows around the boundary were 16:57 and 16:58 UTC; the 16:59 minute was absent on both sides.

This makes a transient failure in the original monthly download less likely. However, the provider's public notice confirms special trading breaks on Friday 3 July 2026 but does not expose the exact XAUUSD minute boundary in the accessible notice. Therefore the missing minute is not silently reclassified as a closure: the session calendar remains unchanged, and strict readiness remains false pending authoritative confirmation of the exact schedule.

The original raw Release is immutable and unchanged. No price or timestamp has been synthesized, interpolated, filled, or inserted. The targeted one-day files were held only in the temporary Actions runner and were not added to the canonical raw archive.
