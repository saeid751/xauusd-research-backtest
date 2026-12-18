# XAUUSD 21-month coverage audit — 2026-12-09

Target range (from manifest/plan): 2025-03-01 inclusive to 2026-12-01 exclusive
(March 2025 through November 2026), exactly 21 calendar months.

No Release assets were downloaded in this audit. Statuses below come from
local files (`data/xauusd/`, manifests) and previously recorded audits.

## Month-by-month status

| month | Bid rows | Ask rows | first UTC | last UTC | missing minutes | duplicates | Bid SHA256 | Ask SHA256 | status |
|---|---:|---:|---|---|---:|---:|---|---|---|
| 2025-03 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-04 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-05 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-06 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-07 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-08 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-09 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-10 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-11 | — | — | — | — | — | — | — | — | NOT FOUND / NOT VERIFIED |
| 2025-12 | (verified range) | (verified range) | 2025-12-01 | 2026-01-01 | 0 unclassified | 0 | recorded in Release manifest | recorded in Release manifest | PASS (verified 12-month range) |
| 2026-01 | (verified range) | (verified range) | 2026-01-01 | 2026-02-01 | 0 unclassified | 0 | recorded in Release manifest | recorded in Release manifest | PASS (verified 12-month range) |
| 2026-02 | (verified range) | (verified range) | 2026-02-01 | 2026-03-01 | 0 unclassified | 0 | recorded in Release manifest | recorded in Release manifest | PASS (verified 12-month range) |
| 2026-03 | 38220 | 38220 (manifest) | 2026-03-01T00:00Z | 2026-03-31T23:59Z | 1 boundary minute | 0 | bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b | (Release manifest) | PASS (verified range; bid checksum matches git blob) |
| 2026-04 | 35279 | (verified) | 2026-04-01T00:00Z | 2026-04-30T23:59Z | 1 boundary minute | 0 | d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9 | (Release manifest) | PASS (verified range) |
| 2026-05 | 36540 | (verified) | 2026-05-01T00:00Z | 2026-05-31T23:59Z | 1 boundary minute | 0 | 3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a | (Release manifest) | PASS (verified range) |
| 2026-06 | 36479 | (verified) | 2026-06-01T00:00Z | 2026-06-30T23:59Z | 1 boundary minute | 0 | 4b0221ed79424227e3206e1a3a33470b652dcc2c6db355a8debcdf6db9e856e8 | (Release manifest) | PASS (verified range) |
| 2026-07 | 37739 | (verified) | 2026-07-01T00:00Z | 2026-07-31T20:59Z | 181 weekend closure | 0 | 7846a2b52d13db685331341c8b21c84c446cee71a581c12d09044d09efb2ce4b | (Release manifest) | PASS (verified range) |
| 2026-08 | 36720 | (verified) | 2026-08-02T22:00Z | 2026-08-31T23:59Z | 1 boundary minute | 0 | 74ce60177795a1c9654daa1c99b6e31409f4e334e1cceed54c3da6cdec62ee39 | (Release manifest) | PASS (verified range) |
| 2026-09 | 36720 | (verified) | 2026-09-01T00:00Z | 2026-09-30T23:59Z | 1 boundary minute | 0 | 0ada33adc29887108a3e7360e61fa1045584829d1e42a811ae85aa23064a5f71 | (Release manifest) | PASS (verified range) |
| 2026-10 | 36540 | (verified) | 2026-10-01T00:00Z | 2026-10-30T20:59Z | 1621 weekend closure | 0 | 4970b66773258849efd503d37d4426bad0f7a65989d0524ded0840cae56e1719 | (Release manifest) | PASS (verified range) |
| 2026-11 | 36825 | (verified) | 2026-11-01T00:00Z | 2026-11-30T23:59Z | 1 boundary minute | 0 | bbc9891e5bf5412eb87fcc000fe6de98ce5411075d85c07bf7021154698e5c3e | (Release manifest) | PASS (verified range) |

## Summary

- Total months in range: 21
- PASS: 12
- NOT FOUND / NOT VERIFIED: 9 (2025-03 through 2025-11)
- FAIL: 0 (within this range)
- INCOMPLETE: 0 (within this range)

## Conclusion

A full 21-month backtest is NOT possible yet: 9 months (2025-03..2025-11) are
NOT VERIFIED. They are not silently dropped. The verified continuous subset is
the 12-month range 2025-12..2026-11, for which a baseline backtest already
exists (see `reports/backtests/` and `backtest_march_2026_report.json` for the
March 2026 slice).

## Blocker

- Release verification for 2025-03..2025-11 requires GitHub API access and
  `--confirm-download` consent (blocker B2). No extraction performed.
- 2025-01 sample is INVALID_SAMPLE_DO_NOT_USE (outside this range, but noted).
- 2026-12 partial snapshot is outside this range.
