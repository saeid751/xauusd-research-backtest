# Plan A — Preliminary static spread-point scenario stress (not a broker-net replay)

Date: 2026-12-31
Branch: research/plan-a-independent-hypothesis-tests-20261230

## Inputs and reproducibility
- Reused immutable GitHub Actions artifacts, without another raw-data download:
  - 23-family batch artifact 18261635050 (workflow 52797519367)
  - Corrected Brooks EXP0002 artifact 18256004641 (workflow 52789728332)
- Concatenated portfolio trade rows: 177,909 total (DEV 138,094; VAL 39,815), 30 distinct family IDs and 90 family/target variants.
- Spread-point distribution came from source audit artifact 18282297127: p50 27 points, p95 62 points.
- Every trade's recorded risk_price was used. Scenario cost formula: spread_points × assumed_point_size / risk_price. One spread-side charge per completed round trip is approximated for BID-OHLC trade records.
- No data files or prior artifacts were changed.

## Results

The point size for the actual suffixed MT5 symbol XAUUSD_l is not verified. Therefore two explicit scenarios were calculated, not a factual point-size assertion:

| Assumed point size | Spread scenario | VAL variants with positive net mean |
|---:|---:|---:|
| 0.01 | 27-point median | 3/90 |
| 0.01 | 62-point p95 | 3/90 |
| 0.001 | 27-point median | 25/90 |
| 0.001 | 62-point p95 | 13/90 |

At assumed 0.01, the only positive variants are the three Volman M1 proxy targets, each with just two VAL trades; they are not statistically useful. All other variants turn negative in this static stress.
At assumed 0.001, some candidates remain positive, but many are low-sample and this scenario is not evidence that the symbol actually uses that point size.

## Limitations / next required step
- This is a static distribution stress, not a timestamp-aligned historical spread replay.
- Spread p50/p95 are applied uniformly to all trades; intraday spread variation is not matched to entry/exit timestamps.
- BID-only OHLC does not provide full Ask-side intrabar paths. The one-spread-per-trade adjustment is an approximation.
- Commission, swap, slippage, latency, news exclusions and dynamic stop/target triggering are not included.
- The exact MT5 `SYMBOL_POINT` and `SYMBOL_DIGITS` for `XAUUSD_l` must be obtained from the actual terminal symbol specification or a verified MT5 export before a broker-net replay.
- Preserve the 2025+ lockbox and all prior artifacts. Do not promote any candidate based on this scenario stress.

## Verdict
This check reinforces that the old zero-spread results are not sufficient for profitability claims. It is a sensitivity diagnostic only; no setup is approved.
