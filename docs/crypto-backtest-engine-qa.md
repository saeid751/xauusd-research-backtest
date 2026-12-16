# Crypto Backtest Engine QA

A local-only engineering harness for Binance daily 1-minute Kline archives.

## Current scope
- Reads existing ZIPs only; no network calls or downloads.
- Supports Spot and USD-M Futures 12-column Kline schemas.
- Detects millisecond vs microsecond timestamps from observed values.
- Requires exactly 1,440 unique, ordered, UTC minute bars per daily file.
- Resamples OHLCV and runs a close-confirmed / next-open EMA crossover baseline.
- Applies explicit fee and slippage assumptions per side.
- Unit/regression suite: 7/7 passed in Deepnote detached run `3bf2209b-d943-42e0-bd21-9af3bb015458` (exit code 0).
- Accepts `cm_futures` as a market and validates its 12-column daily Kline schema; the COIN-M test uses a synthetic fixture, not a downloaded real archive.

## Important limits
This is not a production-grade exchange simulator. Funding, borrow, liquidation, leverage, partial fills, market impact, maker/taker schedules, contract multipliers, symbol tick/lot sizes and exchange outages are not modeled. COIN-M support is schema-level only until a real archive is validated. It must not be used to infer profitability from the 1–2 day pilot. The next research stage requires broad historical coverage, point-in-time symbol universe, delisted instruments, costs, and out-of-sample validation.

## Run
`python -m unittest discover -s tests -v`

See the Deepnote project notebook for the sample-data smoke test and its complete output in the recorded run.
