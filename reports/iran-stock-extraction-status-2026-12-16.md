# Iran/TSETMC archive and backtest readiness — 2026-12-16

## Raw archive inventory and read-back

- Candidate market dates: 7,498 / 7,498 terminal.
- Latest manifest statuses: 5,761 `PASS`, 1,737 `NO_DATA`, 0 pending.
- Canonical raw files: 7,498, totaling 266,665,627 compressed bytes.
- Manifest-to-disk: 7,498 referenced files, 0 missing, 0 orphan.
- Independent read-back: 7,498 / 7,498 `PASS` for gzip, JSON/schema, date/path identity, row validation and SHA-256.
- No raw file was modified.

## Calendar classification correction

The earlier calendar check treated every TSE/IFB IndexB2 date as a trading day. This over-counted unchanged carry-forward rows. The updated logic compares the index close/high/low values against the preceding index row.

Across the cached index history in scope:
- 4,288 dates show index movement.
- 57 dates are unchanged carry-forward rows.
- 1 date is the first TSE index record and has no predecessor.

Of the 18 dates previously flagged as archive gaps, 7 are unchanged in both TSE and IFB and are now classified as carry-forward/no-trading:
- 2015-07-19
- 2025-06-16
- 2025-06-18
- 2026-02-28
- 2026-03-03
- 2026-03-04
- 2026-03-07

The remaining 11 dates are unresolved:
- 2008-12-04 — first index record, no previous index row.
- 2009-07-16
- 2009-09-12
- 2009-09-20
- 2017-12-14
- 2018-07-26
- 2023-01-15
- 2023-03-27
- 2024-08-07
- 2025-02-08
- 2026-03-02

For the 10 later dates, at least one of the TSE/IFB index close/high/low values changed from the previous index row. This is an index-activity signal, not definitive proof of stock trading. The first 2008-12-04 row remains unverified because no previous index record exists.

## Targeted market-wide endpoint re-queries

Two bounded probes were performed for the 18 candidate dates:
- Initial request: 7 HTTP-200 `NO_DATA`; 11 request timeouts at an 8-second deadline.
- Retry of the 6 index-movement dates that timed out, using a 20-second deadline: all 6 returned HTTP-200 `NO_DATA`; 0 `PASS`; 0 `ERROR`.

Append-only evidence files:
- `data/manifests/tsetmc_gap_retrievals_20261216.jsonl`
- `data/manifests/tsetmc_gap_retrievals_20261216_retry1.jsonl`

No recovery raw files were written and the canonical archive was not changed.

## Per-instrument cross-check

Three representative full histories were queried without persistence:
- فولاد: 4,703 rows; 2007-03-11 through 2026-12-15; SHA-256 `7aea92b6a21cab67050aca20a45018638fbbde692ea44b9868cf18b79d36d2fa`.
- وبملت: 4,303 rows; 2009-02-15 through 2026-12-15; SHA-256 `16bf26eaba3db848587c5dd93a4333d701c842aa2d3dd8cc1a3dc05d49be8093`.
- بپاس: 3,597 rows; 2012-01-08 through 2026-12-15; SHA-256 `50f5ce5c2256ffb1065bd90c74f1b017dbb0bdc0568eb228400aad471f7b0378`.

For six of the unresolved dates, the sample histories contain only placeholder rows with zero trade counts and zero high/low; four other dates are absent from all three sample histories and one 2009 date is absent from the sample histories. No valid traded OHLC was recovered. This small sample does not prove that the entire market was closed. The 11 dates remain unresolved pending a valid stock-level source or official trading-calendar evidence; no placeholder or synthetic candles are used.

## Code fixes and tests

- Integrity-audit resume now compares the latest audit record with the latest manifest artifact identity (raw path and byte counts); new audit records also store compressed/raw SHA-256. A prior PASS for a different raw artifact is not reused.
- Calendar classification now separates index movement, unchanged carry-forward, and the first index record.
- Regression tests cover artifact identity, hash mismatch, index movement, carry-forward, and first-index-record handling.
- Python compilation passed for the archive, runner, audit, reconciliation, calendar, corporate-action, and backtest-builder modules.
- Regression suite: **22 / 22 PASS**.

## Storage and backtest gate

- Raw archive remains in the private Deepnote project; this branch contains code/docs only, not the 266 MB raw archive.
- A dedicated `IRAN_KAGGLE` integration is not connected. Do not reuse the separate `CRYPTO_KAGGLE` integration.
- Final backtest-ready dataset is blocked until the 11 unresolved dates are recovered or explicitly quarantined, corporate-action checks pass, and the final builder completes.
- No strategy backtest has been run.
- No raw deletion, overwrite, paid operation, or public release occurred.

Branch: `fix/iran-market-calendar-audit-identity-2026-12-16` (not merged to `main`).
