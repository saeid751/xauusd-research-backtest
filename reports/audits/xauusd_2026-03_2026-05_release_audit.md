# XAUUSD March-May 2026 final Release and content certification

**Status: PASS — final independent audit completed 2026-12-09.**

- GitHub Actions run: [48256765207](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48256765207)
- Audited commit: `756a2ddc2464a72892281ecbd32ea628d2d4cc5d`
- Scope: the already-published March raw, April raw, May raw v2, and May research v2 Release assets.
- This certifies these exact published artifacts against the checks below; it does not claim that every minute of April was present or that the annual extraction/backtest is complete.

## Final results

| Dataset | Rows per side | Expected session M1 | Observed session M1 | Missing expected | Out-of-session rows | Result |
|---|---:|---:|---:|---:|---:|---|
| March 2026 raw | 38,220 | 30,480 | 30,480 | 0 | 7,740 | PASS |
| April 2026 raw | 35,279 | 28,980 | 28,979 | 1 | 6,300 | PASS within existing QC thresholds |
| May 2026 raw v2 | 36,540 | 28,829 | 28,829 | 0 | 7,711 | PASS / strict-ready |
| May 2026 research v2 | 28,829 | 28,829 | 28,829 | 0 | 0 | PASS / research-eligible |

All out-of-session raw rows in the audited archives are flat, zero-volume bars. No out-of-session non-flat or positive-volume exceptions were found. Bid and Ask timestamps match exactly in all four datasets; negative Ask-minus-Bid close spreads: zero.

### April's one documented minute

April has exactly one missing expected session minute: `2026-04-02T20:59:00Z`, the final M1 slot before the Good Friday closure. It was not synthesized or filled. Coverage is 28,979 / 28,980 = **99.9965%** and the longest missing expected-session run is one minute. This passes the established gates (coverage >=99.5%; longest missing run <=10 minutes). The other four detected gaps are expected Good Friday/weekend closures; there are zero unclassified gaps.

## Integrity and content checks

For all four published Release assets, the workflow verified:

1. Release exists and is published (not draft or prerelease).
2. Exact asset name and byte size.
3. GitHub Release API SHA-256 digest, where provided.
4. Downloaded asset byte count and full-file SHA-256.
5. Tar archive opens; exactly two CSV files and one valid JSON manifest; no duplicate, unsafe, or non-file members.
6. Embedded Bid/Ask CSV SHA-256 and byte sizes match the pinned source/derived lineage.
7. CSV header, month boundaries, Unix-millisecond minute alignment, row count, strictly increasing unique timestamps, finite numeric values, positive OHLC, valid OHLC geometry, and nonnegative volume.
8. Bid/Ask timestamps are exactly aligned and Ask close is never below Bid close.
9. Session membership is recomputed independently using the reviewed New York DST-aware calendar for March/April and the official Dukascopy XAU/USD 2026 Trading Breaks API calendar for May.
10. Manifest lineage and session counts match the independently parsed CSV content.

The May calendar check specifically confirms the official Memorial Day break begins at 18:29:59 UTC (14:29:59 EDT). Therefore the 89 minutes from 13:00 through 14:28 New York time are valid session rows and remain included in May v2. The superseded May raw v1/research v1 must not be substituted for the audited v2 assets.

## Published asset identities

| Dataset | Release tag | Asset size | Asset SHA-256 |
|---|---|---:|---|
| March raw | `xauusd-data-2026-03-2026-03-01-2026-04-01-v1` | 1,076,388 B | `67a41210bfa4958271d92850329c3d697ca4cf546ad9549cf007dc56e46697b6` |
| April raw | `xauusd-data-2026-04-2026-04-01-2026-05-01-v1` | 978,162 B | `a554b55230c1cdfd572c12f36ffd49ed7a42bba1978e51a1e08d71262474a4c8` |
| May raw v2 | `xauusd-data-2026-05-2026-05-01-2026-06-01-v2` | 971,130 B | `43650497443b95df6a7693c12d14080684a03210b3799e614420c332e019db1c` |
| May research v2 | `xauusd-research-session-2026-05-v2` | 914,716 B | `89657dc20fdc7a5ec0aa99bb0eaba128a64f3feb2002ac26fbe3d4715b754b38` |

## Regression tests

- Reviewed Good Friday/session-calendar suite: 19 tests passed.
- Official Dukascopy 2026 break-calendar test: 1 test passed.
- Total in final CI run: **20 tests passed**.
- Full independent Release/content audit: **4 of 4 assets PASS**.

## Audit-code correction history

The first audit-code run exposed a typo in the verifier's pinned May Ask SHA-256 (the expected literal was missing its final `9`). The published archive member, its manifest, and the QC report all contained the same correct 64-character digest. The verifier literal was corrected to the recorded value and the complete workflow passed. No data file, Release asset, manifest, or QC threshold was changed to make the test pass.

## Scope and safety

- No Dukascopy market-data re-extraction or re-download was performed.
- Only the already-published Release assets were downloaded for independent verification.
- No raw CSV or Release asset was overwritten.
- `main` was not changed or merged.
- PR #15 remains open and unmerged; the audit code and evidence are on the separate audit branch.

**Final disposition:** March, April, May raw v2, and May research v2 have passed the independent artifact and content audit above. April's single one-minute feed gap remains explicitly documented, not concealed or repaired.
