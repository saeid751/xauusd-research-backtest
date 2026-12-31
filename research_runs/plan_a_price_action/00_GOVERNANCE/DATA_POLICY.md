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

## User-confirmed carrying cost and spread policy (2026-12-31)

## Spread-field fidelity qualification
- A user-supplied LiteFinance XAUUSD_l snapshot on 2026-12-20 showed Sell 3657.36, Buy 3657.62, spread 26 points, 100 Oz per lot and point value USD 1.00. This implies a working `SYMBOL_POINT=0.01` (0.26 / 26), but it is an inference from that snapshot, not a direct MT5 property export and not proof that point size was constant throughout the historical archive.
- MQL5's official book notes that the spread stored in quote/bar history may be the minimum spread in a bar; exact average/maximum spread requires tick-level analysis. Thus the M1 `spread` field is a proxy/sensitivity input, not necessarily the spread at the actual entry/exit tick.
- For true broker execution validation, prefer LiteFinance historical Bid/Ask tick data. If only M1 `spread` is available, label the replay as a bar-spread proxy and report unknown/outlier exposure separately; do not call it exact broker-net.

- Swap: 0, as explicitly clarified by the user. Do not apply a swap charge in Plan A runs unless the user changes this setting.
- Spread: variable and nonzero; do not assume zero spread. The archived M1 `spread` column is populated for all 188 monthly files and is integer-valued in points.
- Source audit: 5,517,635 numeric spread rows; 5,390,008 positive, 127,627 zero; p50 27 points; p95 62 points; maximum 3,776,000 points.
- Exact MT5 `XAUUSD_l` `SYMBOL_POINT` remains unverified. No points-to-price conversion or cost-aware replay may be represented as broker-net until this is verified and high-spread outliers are classified.

## Execution-side limitation
The currently catalogued archive is a BID-side OHLC export with a historical spread-points field. The user has clarified that swap is zero, not that spread is zero. Any previous zero-spread proxy must be labelled as such and must not be treated as broker-net. The spread column does not provide independently verified Ask OHLC or intrabar Ask paths.

## Prohibited
No synthetic candles, fill-forward, invented rows, silent timestamp conversion, destructive repair of originals, or use of the 2025+ lockbox for tuning.
