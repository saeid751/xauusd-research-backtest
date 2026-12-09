# XAUUSD March-May 2026 Release audit

**Status: IN PROGRESS — do not treat this report as final certification.**

The read-only verifier is implemented at `scripts/verify_published_xauusd_releases.py`.

## Current scope

- March 2026 raw Release
- April 2026 raw Release
- May 2026 immutable raw Release (expected to remain review-required)
- May 2026 research Release v2 (supersedes research v1)

## First independent run

GitHub Actions run 48254060414 downloaded the published Release assets and verified Release metadata, exact asset sizes, and full-asset SHA-256 through the May research v2 download. The archive-internal verification then found that one expected May research CSV hash was not present among the tar members.

This is an unresolved integrity discrepancy. The verifier was deliberately left strict; no expected hash was changed and no QC gate was weakened. The next run is configured to expose all member names, sizes, hashes and the embedded manifest so the discrepancy can be traced to the exact archive member.

## Safety

No Dukascopy download, source-data rewrite, Release overwrite, or merge to main was performed.
