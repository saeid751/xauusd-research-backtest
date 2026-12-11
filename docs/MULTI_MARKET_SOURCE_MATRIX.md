# Multi-market candle-source matrix

This is the fixed source-selection record for the shared flat candle archive. It is a source/coverage assessment, not authorization to download every instrument.

## One shared storage contract

All markets use the same canonical flat candle directory:

`data/output/xauusd_all/`

The directory name is legacy XAUUSD naming; it is the one shared root, not a separate store per market. File names must carry market, provider, instrument, timeframe, month and price side/basis so different feeds cannot be confused.

Every manifest row must record at least:
- `market`, `provider`, `provider_instrument_id`, `display_symbol`, `venue_or_contract`;
- `timeframe`, `bar_open_utc`, `price_side_or_basis`, `quote_currency`;
- `volume_type` (tick volume, base volume, quote volume, trade count, or unavailable);
- `session_calendar_id`, `timezone`, `adjustment_mode`, `source_file`, `source_sha256`;
- row count, UTC bounds, duplicate count, missing-interval report, OHLC checks, and build/software versions.

Do not mix price series from different providers or instruments without explicit provenance. Do not fill missing bars or fabricate prices. Derive higher timeframes from validated M1 where source coverage permits; direct-provider timeframes may be retained separately and cross-checked.

## Source choices and limitations

| Market | Preferred source / instrument | Published coverage evidence | Important limitation | Readiness |
|---|---|---|---|---|
| XAUUSD | Dukascopy `xauusd`, Bid and Ask | Existing canonical archive: 283 completed months, May 2003–Nov 2026 | OTC broker feed; not identical to LiteFinance execution prices | Existing archive; MTF final gate pending |
| EUR/USD | Dukascopy `eurusd`, Bid and Ask | M1/M5/M15/M30/H1/H4 from May 4, 2003; daily/monthly page reports earlier daily coverage from Mar 1, 1973 | Provider-specific OTC prices and tick-volume semantics; validate the exact instrument page and monthly coverage before bulk extraction | Provider identified; no extraction started |
| Dow Jones | Dukascopy `usa30idxusd` as a US30 CFD proxy | M1/M5/M15/M30/H1/H4/D1/MN1 from Sep 30, 2013 | This is a CFD that follows the Dow Jones 30, not the official DJIA index level. Official DJIA data is licensed by S&P Dow Jones Indices; free full-history official intraday data is not established | Proxy available; user must accept CFD or choose licensed official index |
| Iranian equities | TSETMC instrument/trade endpoints; map ticker to `InsCode` | Community endpoint catalog identifies historical trade endpoint `Trade/GetTradeHistory/{InsCode}/{DEven}/false` and adjustment endpoint `ClosingPrice/GetPriceAdjustList/{InsCode}` | Public endpoints are not a stable, formally versioned API contract. Historical intraday availability, symbol changes, suspensions, corporate actions, and exchange-session calendars require a one-symbol pilot and reconciliation | Experimental; no bulk extraction started |
| Crypto spot | Binance public market-data archive/API | Public monthly/daily Kline files and checksum files; public market-data-only REST endpoint does not require an API key | Spot and futures are different markets. Current trading-symbol lists do not by themselves prove full coverage for delisted assets. Spot timestamps change to microseconds from 2025-01-01 in the archive | API identified; symbol universe and spot/futures scope not yet selected |

## Provider implementation rules

### Dukascopy family (XAUUSD, EURUSD, US30 proxy)
- Pin `dukascopy-node@1.52.0`; do not silently upgrade.
- Use month-sized [from, to) windows, UTC timestamps, M1, volumes enabled, flat candles retained, Bid and Ask requested separately.
- Reuse valid existing monthly files and cache; do not re-download verified months.
- For `usa30idxusd`, record `instrument_type=CFD` and `proxy_for=DJIA`; never label it official DJIA cash-index data.

### Binance
- Prefer the public archive files and their adjacent checksum files for long history; use the public market-data-only API for bounded gaps or verification.
- Normalize the Spot timestamp unit correctly: microseconds from 2025-01-01 onward in the public archive; do not assume all files are milliseconds.
- Preserve base volume, quote volume, trade count and taker-buy fields separately. Do not collapse these into a generic broker tick-volume field.
- Keep Spot and USD-M/COIN-M futures in separate instrument identities.

### TSETMC
- Require an `InsCode` mapping and a pilot request before any bulk range.
- Use HTTPS with certificate verification enabled; never copy clients that disable TLS verification.
- Fetch historical trades by trading date, aggregate only observed trades into M1, and record empty/no-trade sessions explicitly.
- Store raw trade responses and corporate-action/price-adjustment events separately from derived bars. Do not back-adjust raw intraday bars without a documented factor series.
- Validate Jalali/Gregorian date conversion and `Asia/Tehran` timestamps against official session calendars and sample daily OHLC.

## Required user decisions before non-XAUUSD bulk extraction
1. Dow Jones: accept the `USA30.IDX/USD` CFD proxy (from 2013-09-30 M1) or require official DJIA index data with a licensed source.
2. Crypto: choose Spot or Futures and the symbol universe (for example, BTCUSDT/ETHUSDT or all eligible symbols).
3. Iran: provide or approve the stock universe/market segments for the first TSETMC pilot.

No bulk download for these markets has been started. The code should be provider-adapter based so one extraction engine, manifest, resume policy and flat output directory serve every market without pretending the data sources are interchangeable.
