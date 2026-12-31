# Multi-Market Roadmap

## Market order

1. **XAUUSD — reference implementation.** Complete historical archive, validate data architecture, then run full strategy research.
2. **Dow Jones family — instrument must be specified.** Decide whether the target is DJIA cash index, Dow futures (YM), or a broker CFD such as US30. These are separate datasets.
3. **EURUSD — OTC FX.** Choose the primary feed and, if available, retain a second feed for cross-source comparison. Bid/Ask alignment and broker-specific spread matter.
4. **Nasdaq family — instrument must be specified.** Decide Nasdaq Composite, Nasdaq-100, NQ futures, or NAS100 CFD. Do not mix them.
5. **Iran equities and funds.** Research proposal and 15 setup specifications created (2026-12-31). Status: PLANNED — awaiting historical data. Backtest engine skeleton created. See `research-hub/iran-equities-research-proposal.md` and `research-hub/iran-equities-setups.md`.
6. **Cryptocurrencies.** Choose exchanges and spot/perpetual markets explicitly; preserve venue-specific OHLCV, funding, fees, and market-status data.

## Default history target

Aim for **10 years per instrument** where it exists and is legally/technically available. If an instrument did not exist for 10 years, begin at inception and record the reason. If a provider offers a shorter reliable history, report the actual range and do not silently substitute another contract or venue.

## Per-market readiness checklist

Before full extraction:
- canonical instrument and provider symbol approved;
- source documentation and license reviewed;
- supported start date and timeframe resolution checked;
- session calendar/timezone known;
- data format and bid/ask/volume semantics understood;
- one minimal integrity/availability check completed.

After this check, run the full target range in resumable chunks. No repeated multi-week trial cycles unless the source or symbol changes.

## Market-specific considerations

### Dow Jones
Cash index vs YM futures vs US30 CFD have different price formation, hours, contract rolls, and costs. Pick one primary instrument first; other variants can be separate comparison datasets.

### EURUSD
OTC spot FX has provider-dependent quotes. Use a single consistent Bid/Ask source for primary backtests. Broker MT5 data can be a comparison feed.

### Nasdaq
Nasdaq Composite, Nasdaq-100, NQ futures, and NAS100 CFD are distinct. Decide the intended trading instrument before data collection.

### Iran equities
Use a dedicated adapter and corporate-action model. Adjusted and unadjusted prices must both be retained or clearly versioned. Do not apply global FX/crypto assumptions to the Iranian exchange.

### Crypto
Specify exchange, spot/perpetual, quote currency, contract type, and funding/fee model. 24/7 trading means weekend-gap rules differ from FX and equities.

## Current status

- XAUUSD: `DATA_PARTIAL / IN_PROGRESS` based on historical reports; final coverage audit remains required.
- Dow Jones: `PLANNED`.
- EURUSD: `PLANNED`.
- Nasdaq: `PLANNED`.
- Iran equities: `PLANNED`.
- Crypto: `PLANNED`.

Do not advance a market status without evidence and a dated report.