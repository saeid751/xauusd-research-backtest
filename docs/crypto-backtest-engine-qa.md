# Crypto Backtest Engine QA

A local-only engineering harness for Binance daily 1-minute Kline archives.

## Verified regression status
- Full Deepnote suite: **28/28 passed**, exit code 0, in 0.379 seconds.
- Run ID: `dbcab078-312e-47d4-a565-51cf875cba63`.
- Test discovery: `python -m unittest discover -s tests -p 'test_*.py' -v`.
- Covers generic Spot/USD-M engine behavior, dedicated COIN-M parser and inverse P&L, mocked COIN-M downloader routing, and Spot/USD-M pilot parser validation.
- Seven relevant source/test files in GitHub were compared byte-for-byte with the Deepnote project before the run; all matched.
- The five original pilot ZIPs are independently mirrored as binary files on branch `research/crypto-data-archive` (329,787 bytes total), separate from this code branch. Their byte counts and SHA-256 values match the validated local pilot manifest.

## Data smoke test
- Reads only five pre-existing local daily ZIPs; no network calls or downloads.
- Five archives passed ZIP CRC, schema, UTC timestamp, 1,440-row daily coverage, ordering, uniqueness, OHLC, volume, and close-time checks.
- Total 7,200 M1 rows; resampled to 1,440 M5 bars.
- EMA 9/21 baseline executes at next bar open and includes 4 bps fee + 2 bps slippage per side.
- The 1–2 day sample is an engineering smoke test only, not profitability evidence.

## COIN-M implementation
- COIN-M is handled by `scripts/crypto/coinm_kline_validation.py`, separate from the generic USD-M engine to preserve inverse-contract volume semantics.
- Ten dedicated parser/P&L tests plus one mocked download integration test passed.
- The downloader integration test uses a fake session; no real COIN-M data was fetched.
- No real COIN-M archive has been downloaded or validated.

## Remaining research requirements
This is not a production-grade exchange simulator. Funding, borrow, liquidation, leverage, partial fills, market impact, maker/taker schedules, symbol tick/lot sizes and exchange outages are not fully modeled. Research-grade work still requires broad historical coverage, point-in-time symbol universe, delisted instruments, full cost modeling, and independent out-of-sample validation.

## GitHub Actions
The crypto workflow and extraction regression workflow both returned failure with `runner_id=0`, no job steps and no retrievable logs. GitHub-hosted test execution is therefore unresolved; this does not contradict the successful 28/28 Deepnote run.

## Run
`python -m unittest discover -s tests -p 'test_*.py' -v`

See the Deepnote project notebook for the complete executed output.
