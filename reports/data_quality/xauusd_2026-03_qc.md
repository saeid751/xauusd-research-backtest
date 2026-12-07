# XAUUSD 2026-03 — M1 extraction QC

- **Status:** `QC_PASSED`
- **Source:** Dukascopy via `dukascopy-node` 1.52.0 (`-i xauusd -t m1 -v -fl -f csv`, UTC)
- **Window:** `2026-03-01` .. `2026-04-01` (exclusive), one calendar month
- **Files:** `data/xauusd/2026/03/`
- **Extraction:** 1 attempt per side, no retries needed; no existing file was re-downloaded.

## Files

| side | file | rows | bytes | first UTC | last UTC | SHA-256 |
|---|---|---:|---:|---|---|---|
| bid | `xauusd-m1-bid-2026-03-01-2026-04-01.csv` | 38,220 | 2,166,738 | 2026-03-01T00:00:00Z | 2026-03-31T23:59:00Z | `bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b` |
| ask | `xauusd-m1-ask-2026-03-01-2026-04-01.csv` | 38,220 | 2,166,930 | 2026-03-01T00:00:00Z | 2026-03-31T23:59:00Z | `cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc` |

## Checks

| check | bid | ask |
|---|---|---|
| columns `timestamp,open,high,low,close,volume` | pass | pass |
| rows | 38,220 | 38,220 |
| duplicate timestamps | 0 | 0 |
| strictly increasing timestamps | yes | yes |
| OHLC violations (`high<low`, `high<max(o,c)`, `low>min(o,c)`, non-positive) | 0 | 0 |
| missing-minute runs | 4 | 4 |
| unexpected gap runs (intra-session, not weekend/holiday/month boundary) | **0** | **0** |
| unexpected gap minutes | **0** | **0** |
| close range | 4,102.175 .. 5,417.175 | 4,103.182 .. 5,417.955 |

The 4 runs in each side are the three March weekends plus the month-end boundary; all are
market closures, not missing data. No bar was filled, shifted, deduplicated or rewritten.

## Bid/Ask alignment

| item | value |
|---|---|
| common timestamps (inner join) | 38,220 |
| bid-only / ask-only timestamps | 0 / 0 |
| spread (ask.close − bid.close) min / median / mean / max | 0.10 / 0.79 / 1.186 / 11.561 |
| negative spread rows | 0 |

Bid and ask are stored separately and were not merged. The maximum spread (11.561) is a
high-volatility minute; it is retained as source data, not clipped.

## Provenance cross-check

The bid file's SHA-256 equals the `raw_m1_sha256` recorded for 2026-03 in
`data/xauusd/manifest.csv` (`bc499555…9821b`) and its row count equals the recorded
`raw_m1_rows` (38,220). The extraction therefore reproduces the previously recovered
raw March file exactly, from the original source, with no re-download of any stored copy.

## Limitations

- Only M1 was extracted and committed; M5/M15/H1/H4/D1/W1 are derived layers and are not built here.
- Volume is the `dukascopy-node` CLI default unit, not a centralized-market volume.
- `data/xauusd/manifest.csv` describes the earlier clean/raw recovered set; its clean-file
  hashes are unchanged and were not recomputed in this step.
