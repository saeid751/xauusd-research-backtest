# XAUUSD 2026 raw archive v2 repackaging audit

**All five v2 Releases passed QC, strict research readiness, and post-publication re-download verification.**

The v2 archives were rebuilt only from the existing immutable v1 raw Releases. No Dukascopy market-data re-download occurred, and the source Bid/Ask CSV files were not edited.

| Month | Bid rows | Ask rows | Expected session minutes per side | Missing expected minutes | Non-flat out-of-session exceptions | Status | Raw v2 asset |
|---|---:|---:|---:|---:|---:|---|---|
| 2026-05 | 36,540 | 36,540 | 28,829 | 0 | 0 | STRICT_READY | `xauusd-2026-05-v2.tar.gz` |
| 2026-06 | 36,479 | 36,479 | 30,119 | 0 | 0 | STRICT_READY | `xauusd-2026-06-v2.tar.gz` |
| 2026-07 | 37,739 | 37,739 | 31,379 | 0 | 0 | STRICT_READY | `xauusd-2026-07-v2.tar.gz` |
| 2026-08 | 36,720 | 36,720 | 29,100 | 0 | 0 | STRICT_READY | `xauusd-2026-08-v2.tar.gz` |
| 2026-09 | 36,720 | 36,720 | 30,209 | 0 | 0 | STRICT_READY | `xauusd-2026-09-v2.tar.gz` |

All manifests record calendar version `dukascopy_xauusd_breaks_2026_v1`, `QC_PASSED`, `research_eligible=true`, and `strict_research_eligible=true`.

## Immutable v2 Releases

| Month | Release tag | Asset size | GitHub asset SHA-256 |
|---|---|---:|---|
| 2026-05 | `xauusd-data-2026-05-2026-05-01-2026-06-01-v2` | 971,130 B | `43650497443b95df6a7693c12d14080684a03210b3799e614420c332e019db1c` |
| 2026-06 | `xauusd-data-2026-06-2026-06-01-2026-07-01-v2` | 1,011,456 B | `32801009d0b521d9834eeea24e0fb65d970377926785a51023f392855266ce66` |
| 2026-07 | `xauusd-data-2026-07-2026-07-01-2026-08-01-v2` | 1,009,066 B | `f664eb6c43bf8fe6254c362386a27be9cc36ab93065480a487aea84bc36bfc7e` |
| 2026-08 | `xauusd-data-2026-08-2026-08-01-2026-09-01-v2` | 954,991 B | `1a6b86f3f0fdf614aacc447424004582cbfbc189c0fa1dd33aed1aa2d0306a2c` |
| 2026-09 | `xauusd-data-2026-09-2026-09-01-2026-10-01-v2` | 994,700 B | `f9b8ff2320242d8223a5bd49a28d40ce7d3f3baa617865c4906422b72d958794` |

The v1 raw Releases remain unchanged. The v2 assets contain the same raw candle CSVs with corrected provider-calendar metadata and QC results.

## Session-only research Releases

All five months now also have separate session-only research Releases, each independently re-downloaded and verified:

- May: `xauusd-research-session-2026-05-v2`
- June: `xauusd-research-session-2026-06-v1`
- July: `xauusd-research-session-2026-07-v1`
- August: `xauusd-research-session-2026-08-v1`
- September: `xauusd-research-session-2026-09-v2`

The earlier May and September research v1 Releases are superseded; they remain immutable for audit history.
