# Crypto Backtest Engine QA

A local-only engineering harness for Binance daily 1-minute Kline archives.

## Current scope
- Reads existing ZIPs only; no network calls or downloads in the engine QA notebook.
- Parses Spot and USD-M Futures with their common 12-column Kline schema.
- Parses COIN-M through a separate schema-preserving module; contract quantity and base-asset volume remain distinct.
- Detects Spot microsecond timestamps from observed values; USD-M and COIN-M use millisecond timestamps.
- Requires exactly 1,440 unique, ordered, UTC minute bars per daily file.
- Resamples Spot/USD-M OHLCV and COIN-M volume fields through separate resamplers.
- COIN-M inverse PnL primitive requires an explicit contract multiplier and reports gross PnL in the base asset.
- The generic EMA backtest deliberately refuses COIN-M until inverse-contract accounting, costs, funding, and settlement-asset equity are modeled.

## Important limits
This is not a production-grade exchange simulator. Funding, borrow, liquidation, leverage, partial fills, market impact, maker/taker schedules, contract multipliers per symbol, tick/lot sizes and exchange outages are not fully modeled. It must not be used to infer profitability from the 1–2 day pilot. The next research stage requires broad historical coverage, point-in-time symbol universe, delisted instruments, realistic costs, and out-of-sample validation.

## Run
`python -m unittest discover -s tests -v`

The Deepnote project contains separate local-only engine and COIN-M parser QA notebooks.

## Raw pilot data

The five-file binary Binance pilot archive is stored separately on branch `research/crypto-data-archive`. This branch is for code, parser tests and research QA. The raw archive is still only a pilot and is not sufficient for a profitability backtest.
