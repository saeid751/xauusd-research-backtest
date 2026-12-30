# Plan A Price Action — Data Policy

## Immutable source
Use the existing LiteFinance MT5 XAUUSD_l archive only. Expected archive SHA-256:
`adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.

The GitHub Release metadata confirms a 79,310,569-byte asset with this digest. A successful metadata lookup is not a successful data transfer. Every runner must download, hash-check, inspect archive members, extract only approved M1 source files, and produce a file-level manifest before analysis.

## Allowed processing
- Parse source timestamps without changing their timezone convention.
- Sort and deduplicate only exact duplicate timestamp/OHLC rows; conflicting duplicates fail closed.
- Derive M5/M15/H1 from observed M1 bars only.
- Do not forward-fill missing intervals or synthesize OHLC rows.
- Preserve raw files byte-for-byte.

## Required audits
- Archive SHA-256 and member inventory.
- Expected monthly coverage and source-file SHA-256.
- Timestamp range, monotonicity and duplicate/conflict counts.
- OHLC invariants and missing interval statistics.
- M1-to-derived timeframe alignment and incomplete-bar exclusion.
- Explicit separation of source BID observations from any zero-spread execution proxy.

## Execution-side limitation
The currently catalogued archive is a BID-side OHLC export. The user's previously stated zero-spread broker setting may be recorded as an assumption, but it does not turn BID observations into independently verified ASK data. Any zero-spread proxy must be labelled as such; no claim of independent Bid/Ask verification is allowed.

## Prohibited
No synthetic candles, fill-forward, invented rows, silent timestamp conversion, destructive repair of originals, or use of the 2025+ lockbox for tuning.
