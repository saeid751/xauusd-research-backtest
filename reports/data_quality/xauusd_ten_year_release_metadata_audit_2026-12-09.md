# XAUUSD ten-year raw Release metadata audit — 2026-12-09

## Scope and method

- Repository: `saeid751/xauusd-research-backtest`
- Branch snapshot audited: `47d151133989d7546a98ed8f229ff13d14befd8e`
- Target range: 2016-12-01 inclusive through 2026-12-01 exclusive (120 calendar months: 2016-12 through 2026-11).
- Source: GitHub REST Releases API, pages 1 and 2, `per_page=100` (111 Release records total).
- Included only non-quarantine raw monthly tags matching `xauusd-data-YYYY-MM-YYYY-MM-01-YYYY-MM-01-v1/v2`.
- Excluded tags containing `-quarantine-`, session-only Releases, and yearly/session-derived research Releases.
- No Release asset was downloaded or extracted.

## Results

| Measure | Result |
|---|---:|
| All Release records listed | 111 |
| Non-quarantine raw monthly Release records (v1/v2) | 71 |
| Unique calendar months with a raw monthly Release | 62 |
| Additional version records for months already represented | 9 |
| Target months without a raw monthly Release | 58 |
| Raw monthly Release records without an asset | 0 |
| Raw monthly assets not in uploaded state | 0 |
| Combined size of the 71 raw monthly assets | 66,271,132 bytes |

The 71 raw Release records cover 62 unique months because nine months have more than one immutable version. Release-record count must not be reported as month coverage.

## Unique months with raw monthly Release metadata

2017-02, 2017-03, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11,
2018-01, 2018-03, 2018-04, 2018-05, 2018-06, 2018-08, 2018-09, 2018-10, 2018-11,
2019-02, 2019-04, 2019-05, 2019-06, 2019-08, 2019-10, 2019-12,
2020-01, 2020-02, 2020-03, 2020-04, 2020-05, 2020-06, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11, 2020-12,
2021-01, 2021-02, 2021-03, 2021-04, 2021-05, 2021-06, 2021-07, 2021-08, 2021-09, 2021-10, 2021-12,
2022-01,
2025-12,
2026-01, 2026-02, 2026-03, 2026-04, 2026-05, 2026-06, 2026-07, 2026-08, 2026-09, 2026-10, 2026-11.

## Target months without raw monthly Release metadata

2016-12, 2017-01, 2017-12, 2018-02, 2018-07, 2018-12,
2019-01, 2019-03, 2019-07, 2019-09, 2019-11,
2021-11, 2022-02, 2022-03, 2022-04, 2022-05, 2022-06, 2022-07, 2022-08, 2022-09, 2022-10, 2022-11, 2022-12,
2023-01, 2023-02, 2023-03, 2023-04, 2023-05, 2023-06, 2023-07, 2023-08, 2023-09, 2023-10, 2023-11, 2023-12,
2024-01, 2024-02, 2024-03, 2024-04, 2024-05, 2024-06, 2024-07, 2024-08, 2024-09, 2024-10, 2024-11, 2024-12,
2025-01, 2025-02, 2025-03, 2025-04, 2025-05, 2025-06, 2025-07, 2025-08, 2025-09, 2025-10, 2025-11.

## Priority 21-month range

- 2025-03 through 2025-11: all nine months have no raw monthly Release tag; remain `NOT FOUND / NOT VERIFIED`.
- 2025-12 through 2026-11: all twelve months have raw monthly Release metadata.
- This is metadata-only coverage. It does not certify archive contents, Bid/Ask completeness, checksums, candle QC, or research eligibility.
- The 21-month backtest remains `NOT RUN` until the nine missing months are obtained and fully verified.

## Interpretation and correction

A previously recorded count of 74 present / 46 absent months is superseded by this live API audit. The corrected metadata-only count is 62 present / 58 absent months. The earlier count must not be reused.

The Freebuff runtime's inability to call the GitHub API is an environment limitation, not a repository-wide limitation: this audit was independently performed through the connected GitHub integration.

No data download, extraction, Release publication, deletion, or main-branch change was performed.


## Workflow compatibility finding

The v2 raw Releases for 2026-01 and 2026-02 have uploaded assets named `xauusd-YYYY-MM.tar.gz` (legacy naming), not `xauusd-YYYY-MM-v2.tar.gz`. The ten-year workflow originally looked only for the version-suffixed name and could therefore fall back to v1 even when v2 existed. The workflow now checks both names for v2, preferring the version-suffixed name; v1 lookup is unchanged. Regression test added. Fix commit: `9228300eb1d83477bfe860862f605691c8d00ff9`; test commit: `458453eb457d3318517486ed43af62bb19ac55ed`. Full test execution on the latest HEAD is pending Freebuff validation.
