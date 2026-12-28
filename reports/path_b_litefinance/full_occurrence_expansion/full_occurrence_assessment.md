# Path B LiteFinance — corrected 801-signature full-occurrence assessment

## Execution and persisted evidence

- Successful full-universe workflow: [52317184388](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52317184388), run number 8, conclusion **success**.
- Isolated branch: `run/path-b-litefinance-20261228`.
- Result commit: `5aa820b` (full SHA: `5aa820b` is the run's pushed commit prefix; the workflow log confirms the push).
- Artifact: `path-b-litefinance-full-occurrence-20261228`, ID `18059942811`, 175,375,176 bytes, SHA-256 `64f7d30c759044be78103ef5ad09c7094c49d31096f5286533b91068a7481f77`, retained through 2027-03-28.
- The full raw occurrence CSV is intentionally stored in the Actions artifact, not committed to Git: it is 530,438,970 bytes and exceeds GitHub's 100 MB per-file Git limit. Compact audit, summary and comparison reports were pushed successfully.
- Artifact was downloaded and independently read back. Its ZIP contains six files; CSV row counts, candidate coverage and summary totals were checked locally.

## Data and scan scope

- Source: LiteFinance XAUUSD_l M1 single-quote OHLC Release asset, tag `litefinance-xauusd-l-20261228`.
- The workflow verified the source archive at 79,310,569 bytes and SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 188 monthly M1 files were present in the archive.
- This expansion loaded the 108 M1 files covering 2016-01 through 2024-12, with 3,211,071 valid rows after deduplication. First timestamp: 2016-01-01 02:00 UTC; last: 2024-12-31 21:59 UTC.
- Timeframes: M1, M5, M15, M30, H1, H4, D1, W1, MN1. Only M1, M5, M15, H4 and D1 had candidates in this frozen universe.
- The frozen common DEV/VAL universe contained **801 unique signatures**. Every one of the 801 had at least one accepted occurrence.
- Scan: deterministic PAA signature windows, non-overlap filtering per signature/segment, exact shape correlation >=0.90 against the stored split prototype. The sampled-window counters equal the total-window counters in the scan audit for each scanned timeframe/length/split.
- 2025+ was excluded from this run. The occurrence expansion is not a trading backtest.

## Full-occurrence results

- Accepted occurrences: **1,112,141** total — **855,776 DEV** and **256,365 VAL**.
- Unique candidate IDs represented: **801 / 801**.
- Candidate counts by timeframe: M1 707; M5 68; M15 7; H4 13; D1 6.
- Occurrence rows by timeframe/split:
  - M1: DEV 795,841; VAL 237,898.
  - M5: DEV 55,308; VAL 16,988.
  - M15: DEV 4,289; VAL 1,345.
  - H4: DEV 284; VAL 109.
  - D1: DEV 54; VAL 25.
- Exact correlation across occurrence rows: minimum 0.9000000655; mean 0.9274045030; maximum 1.0.
- Orientation counts: direct 420,426; inverse 417,253; reverse 137,184; reverse-inverse 137,278.
- The comparison file has 801 rows; the per-split summary has 1,602 rows (801 DEV + 801 VAL). Their occurrence totals reconcile exactly to the 1,112,141 raw rows.

## Forward-return diagnostic

Forward H1/H3/H5/H10 values are close-to-close fractional returns after the motif window, measured in **bars of each candidate's timeframe**. Thus H5 is five M1 bars for an M1 motif, but five H4 bars for an H4 motif; these are not equal elapsed durations.

A candidate passed the descriptive joint screen below only when its mean forward return was positive in both DEV and VAL and its positive-outcome fraction was at least 55% in both splits:

| Horizon | Candidates passing joint screen | Passing with at least 10 occurrences in each split |
|---|---:|---:|
| H1 | 4 | 0 |
| H3 | 2 | 1 |
| H5 | 1 | 0 |
| H10 | 8 | 4 |

The only H5 joint-screen candidate is `H4|32|13`: 12 DEV occurrences and 5 VAL occurrences; H5 mean returns were 0.3218% DEV and 0.0163% VAL, with 75% and 80% positive fractions. The VAL sample is only five observations, so this is not reliable evidence of an edge. No H5 candidate passed the joint screen with at least 10 occurrences in each split.

Across all 801 candidates, H5 mean return was positive in both splits for 238 candidates, but only two candidates had a positive-outcome fraction >=55% in both splits; just one candidate met both conditions, and it failed the 10-occurrence-per-split floor. Median H5 positive fractions were 49.72% DEV and 50.30% VAL, close to a coin flip.

## Interpretation and limitations

**No robust or tradable setup has been established.** The 801 items are recurring shape signatures, not directional trade rules. A positive forward return does not specify whether to buy or sell; orientation classes are mixed and no causal side-selection rule has been validated.

Important limitations:
- The 801 signatures were selected using DEV and VAL, so VAL is selection-biased and is not an untouched holdout.
- This is single-quote OHLC only. There is no BID/ASK execution model, spread, slippage, commission, entry/exit logic, SL/TP, position constraints, or MT5 execution test.
- No nested walk-forward, multiple-testing correction, DSR, PBO, WFE, confidence-bound acceptance, or lockbox test was performed.
- H4/D1 segmentation bridges long closures and may also bridge some shorter data outages.
- Forward horizons are timeframe-relative bars, not a common wall-clock horizon.

Do not promote these motifs to an EA or claim profitability. Any next strategy work must define a causal direction/entry/exit contract, use independent data splits, correct for multiple testing, and eventually validate with paired BID/ASK execution data. The 2025+ lockbox remains unused.
