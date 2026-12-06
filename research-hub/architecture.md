# Reusable Research Architecture

## 1. Design principle

Build one reusable pipeline with market-specific adapters. Do not build a separate downloader/backtester from scratch for every market.

```
Market adapter
  -> source acquisition
  -> immutable raw archive
  -> normalization / canonical schema
  -> coverage + quality audit
  -> timeframe construction
  -> feature and signal research
  -> backtest engine
  -> walk-forward / out-of-sample validation
  -> reports + registry + archive manifest
```

## 2. Canonical instrument identity

Never identify an instrument by a casual ticker alone. Store:
- market and asset class;
- canonical instrument name;
- provider symbol;
- venue, exchange, broker, or feed;
- instrument type (spot, CFD, futures, index, stock, ETF, perpetual, etc.);
- contract specifications, tick size, point value, currency, trading hours, timezone;
- corporate actions/roll rules where relevant;
- source license and retrieval method.

Important distinctions:
- Dow Jones cash index, YM futures, and US30 CFD are not interchangeable.
- Nasdaq Composite, Nasdaq-100, NQ futures, and NAS100 CFD are not interchangeable.
- EURUSD is an OTC FX feed; prices can differ by provider.
- Crypto OHLCV is exchange-specific; exchange and market type (spot/perpetual) must be explicit.
- Iranian listed shares require exchange-specific calendars, symbol changes, corporate actions, and price-adjustment policy.

## 3. Historical coverage policy

**Default target for each new market/instrument: at least 10 years of history**, subject to actual source availability, instrument inception, licensing, and quality. Do not fabricate unavailable history or silently substitute another instrument.

For a new market after the pipeline is certified:
- do not repeat multiple small trial downloads;
- perform one minimal metadata/schema/availability check and a small integrity sample;
- then execute the planned full historical extraction in resumable chunks, with explicit start/end and checkpoints;
- stop and report if source behavior, symbol mapping, or schema differs from the certified adapter.

For the current XAUUSD project, preserve the already approved architecture and complete the historical coverage audit before any profitability backtest.

## 4. Timeframes and aggregation

Keep the finest reliable source timeframe as immutable raw data. Derive higher timeframes deterministically with documented session boundaries and timezone rules.

Do not mix:
- Bid and Ask from different sources without a documented reconciliation;
- cash index and futures/CFD prices;
- exchange data from different venues;
- UTC timestamps and local session timestamps without explicit conversion.

No forward-fill or synthetic OHLC bars to hide gaps. Mark partial bars and closed-market intervals separately.

## 5. Quality gates

A dataset cannot be marked `DATA_AUDITED` until:
- requested and actual date coverage are listed;
- source gaps and market-closure gaps are classified separately;
- duplicates, nulls, non-finite values, invalid OHLC and timestamp order are checked;
- bar boundaries and resampling semantics are verified;
- partial first/last bars are identified;
- bid/ask or venue-specific synchronization is assessed;
- raw-to-processed comparisons are reproducible;
- checksums and manifests are recorded.

## 6. Backtest integrity

Before a performance claim:
- predefine signal, entry, stop, exit, expiry, sizing, and costs;
- use correct bid/ask execution side where applicable;
- model spread, commission, slippage, swaps/funding, contract rolls and market sessions where relevant;
- prevent look-ahead, survivorship, data leakage, and same-bar execution ambiguity;
- separate development, validation, and untouched test periods;
- use walk-forward and regime analysis;
- report trade count, expectancy, profit factor, drawdown, return distribution, cost sensitivity, and uncertainty;
- correct for multiple testing / strategy selection bias where many variants are searched.

## 7. Data retention and reproducibility

Retain raw source data unchanged. Store normalized data separately. Every derived artifact must record its parent data version, code commit, parameters, and hash. Re-running the same pipeline with the same inputs and parameters should reproduce the same outputs within documented numerical tolerances.