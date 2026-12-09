# XAUUSD June-November 2026 raw v2 Release audit

**Final result: PASS — six of six immutable raw monthly Releases.**

- GitHub Actions run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/48259471256
- Audited commit: af942355718be4e1a8711ae9911360910b8a80aa
- Audit method: independently downloaded all six published Release assets from GitHub; compared Release metadata, byte sizes and SHA-256; inspected tar members, manifests and both CSVs; independently recomputed the official Dukascopy 2026 XAU/USD session calendar.
- No Dukascopy re-extraction was performed. No raw file or Release was overwritten.

| Month | Rows per side | Expected session minutes | Observed | Missing | Longest missing run | Out-of-session flat/zero rows per side | Boundary partial bars per side | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-06 | 36,479 | 30,119 | 30,119 | 0 | 0 | 6,360 | 0 | 100% |
| 2026-07 | 37,739 | 31,379 | 31,379 | 0 | 0 | 6,360 | 0 | 100% |
| 2026-08 | 36,720 | 29,100 | 29,100 | 0 | 0 | 7,620 | 0 | 100% |
| 2026-09 | 36,720 | 30,209 | 30,209 | 0 | 0 | 6,511 | 0 | 100% |
| 2026-10 | 36,540 | 30,240 | 30,240 | 0 | 0 | 6,300 | 0 | 100% |
| 2026-11 | 36,825 | 28,753 | 28,753 | 0 | 0 | 8,070 | 2 | 100% |

## November provider-boundary exceptions

Two source M1 bars fall in minute slots intersected by official Dukascopy breaks that begin at second 59:

- 2026-11-26T19:29:00Z — official Thanksgiving break begins at 19:29:59Z.
- 2026-11-27T19:44:00Z — official Thanksgiving break begins at 19:44:59Z.

These are retained as source boundary-partial bars in the immutable raw archive and explicitly classified; they are not treated as tradable session minutes and must be excluded from session-only research. No other non-flat/nonzero out-of-session rows were found in any of the six months. Bid and Ask contain the same two boundary timestamps.

## Checks passed for all six months

- Published Release tag and exact asset identity.
- GitHub API asset size and SHA-256 digest; independently downloaded asset byte count and SHA-256.
- Safe tar members, exactly one manifest and two CSV files.
- Manifest identity, QC status, raw file hashes, byte counts and row counts.
- CSV schema, month bounds, UTC minute alignment, strict timestamp ordering and uniqueness.
- Finite numeric data, positive OHLC, valid OHLC geometry and nonnegative volume.
- Independent official session-calendar coverage, missing-minute and longest-gap gates.
- Exact Bid/Ask timestamp alignment and zero negative Ask-Bid close spreads.
- Out-of-session raw rows are flat/zero-volume except the two explicitly classified November provider-boundary partial bars.

## Decision

All six raw v2 archives are verified and already durably stored as GitHub Releases. Re-extraction is not required. The raw Releases remain immutable. This audit certifies the raw monthly archives; it does not by itself certify every derived timeframe or strategy/backtest result.