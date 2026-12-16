# Crypto Backtest Engine QA

A local-only engineering harness for Binance daily 1-minute Kline archives.

## Current scope
- Reads existing ZIPs only; no network calls or downloads.
- Generic EMA engine supports Spot and USD-M Futures 12-column Kline schemas.
- Detects millisecond vs microsecond timestamps from observed values.
- Requires exactly 1,440 unique, ordered, UTC minute bars per daily file.
- Resamples OHLCV and runs a close-confirmed / next-open EMA crossover baseline.
- Applies explicit fee and slippage assumptions per side.
- Generic Spot/USD-M engine suite: 6/6 passed in Deepnote detached run `b0600419-96df-4e80-a758-48cb49b2740b` (exit code 0).
- COIN-M is deliberately handled by the separate `scripts/crypto/coinm_kline_validation.py` module because its contract-volume and base-asset-volume semantics differ from USD-M. It includes an inverse-PnL primitive that requires the explicit contract multiplier.

## COIN-M validation status
The dedicated 10-test suite (`tests/test_coinm_kline_validation.py`) has been copied into the Deepnote QA project. The notebook now discovers all `test_*.py` files, but its combined rerun was blocked by a Deepnote `Rate limit exceeded` response; no successful run is claimed for those 10 tests yet. No real COIN-M ZIP has been downloaded or validated.

## Important limits
This is not a production-grade exchange simulator. Funding, borrow, liquidation, leverage, partial fills, market impact, maker/taker schedules, symbol tick/lot sizes and exchange outages are not modeled. It must not be used to infer profitability from the 1–2 day pilot. The next research stage requires broad historical coverage, point-in-time symbol universe, delisted instruments, costs, and out-of-sample validation.

## Run
`python -m unittest discover -s tests -v`

See the Deepnote project notebook for the sample-data smoke test and its complete output in the recorded run.
