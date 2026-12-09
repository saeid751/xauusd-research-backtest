# April 2026 XAUUSD extraction — QC report

- Task: Issue #1 comment `7538109531` ("مأموریت اجرایی — استخراج ماه دوم XAUUSD (آوریل ۲۰۲۶)")
- Run time: 2026-12-09 02:27–02:33 UTC
- **Status: SUPERSEDED. This was the FAIL run before the calendar fix. See
  `reports/data_quality/xauusd_2026-04_qc.md` for the final PASS report.**
- Status at the time of this run: FAIL (blocked by QC gate). Nothing was published to GitHub.

## Extraction

| item | Bid | Ask |
|---|---|---|
| rows (raw, includes `-fl` flat candles) | 35,279 | 35,279 |
| bytes | 2,004,711 | 2,004,608 |
| first UTC | 2026-04-01T00:00:00Z | 2026-04-01T00:00:00Z |
| last UTC | 2026-04-30T23:59:00Z | 2026-04-30T23:59:00Z |
| SHA-256 | `d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9` | `a216519074c2fcd6cb3663ec1adea8031ca2482e8b75f980dcf29065b90795e9` |

The Bid SHA-256 is byte-identical to `raw_m1_sha256` for 2026-04 in
`data/xauusd/manifest.csv`. The same source and downloader reproduce the same file.

Command:

```
.venv/bin/python scripts/download_xauusd.py --start 2026-04-01 --end 2026-05-01 \
  --sides bid ask --download-only --strict --retries 2
```

Downloader status: `DOWNLOADED_PENDING_REVIEW`, failed=0, missing=0, no_data=0.

## QC gates (policy in docs/DATA_POLICY.md, code in scripts/package_xauusd_month.py)

| gate | result |
|---|---|
| both files exist and are non-empty | PASS |
| row floor (10,000) | PASS (35,279) |
| timestamps ordered, unique, inside `[2026-04-01, 2026-05-01)` | PASS |
| OHLC numeric, finite, positive, valid geometry | PASS |
| out-of-session rows are flat with zero volume | PASS (6,300 rows, all flat/zero) |
| Bid/Ask overlap >= 99.99% | PASS (100%, 35,279 common) |
| no negative spread | PASS (0 rows; min 0.08, median 0.727, mean 1.011, max 7.014) |
| expected-session coverage >= 99.5% | **FAIL — 95.4513%** |
| longest missing expected-session run <= 10 min | **FAIL — 1,380 min** |
| SHA-256 vs manifest | not reached (bundle build stopped at gate) |

## Cause of the failure

- Missing expected-open minutes: 1,381. One is 2026-04-02T20:59Z.
  The other 1,380 run from 2026-04-02T22:00Z to 2026-04-03T20:59Z.
- The audit gap is 2026-04-02T20:58Z -> 2026-04-05T00:00Z: 3,061 unclassified minutes.
- 2026-04-03 is **Good Friday** (Easter 2026 = 2026-04-05). Dukascopy writes no candles for
  that closure; normal weekends do get flat zero-volume candles, Good Friday gets none.
- The project calendar (`market_sessions.py`) models only weekends, the daily 17:00-18:00
  New York break, and US federal holidays. It does not model Good Friday, and this is
  deliberate: `tests/test_market_sessions.py::test_good_friday_is_not_silently_assumed_to_be_a_federal_holiday`
  requires Good Friday to stay unclassified. That test passes (14/14 calendar tests OK).

So this is a real exchange closure, not a data defect. Under the current policy it stays
an unclassified blocker, and the gate must fail.

## What was not done

- No branch, commit, PR or Release was created. `main` is unchanged.
- The monthly bundle was not built; `--verify-archive` had no file to verify.
- Raw CSVs stay local and git-ignored at `data/raw/dukascopy/{bid,ask}/`.
- No Issue comment was posted.

## Next action (needs a decision)

1. Reviewed code change: add a Dukascopy Good Friday closure rule to `market_sessions.py`
   and update the market-session tests, then rerun this task. This changes QC policy, so it
   must be an explicit, reviewed change; thresholds stay as they are.
2. Or: the operator reviews this documented Good Friday gap and accepts it as a known
   closure. The data then still needs an agreed policy path before release.

Local files: `reports/data_quality/xauusd_2026-04_qc.json`,
`reports/data_quality/xauusd_2026-04_build.err`,
`reports/data_quality/xauusd_2026-04_verify.err`.
