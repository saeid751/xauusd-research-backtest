# Retired XAUUSD duplicate archive path — 2026-12-11

## Decision
The only operational flat archive path is `data/output/xauusd_all/`.

The legacy `data/archive/xauusd/monthly/` directory was not a second complete archive. At commit `5d44e93afbbc363210c3b03c9aafd3c72a5598aa`, it contained only:
- `README.md` (which explicitly stated 0 of 141 monthly bundles were verified);
- two zero-byte test placeholders;
- one 103-byte unverified `xauusd-2016-12.tar.gz` placeholder.

It did not contain the claimed 120+21-month bundle set. The folder is retired to prevent it being mistaken for the active data source.

## Canonical archive
Use only `data/output/xauusd_all/` for the existing flat archive. Preserve its files and bytes. Do not re-download, re-extract, overwrite, or delete anything inside it.

## Backtest policy
The primary research/backtest input is the full eligible history from the canonical archive, processed as one continuous dataset. The 120-month and 21-month ranges are not separate archives or separate primary backtests; they are temporal subsets only when needed for diagnostics and out-of-sample evaluation.

## Retired-path inventory evidence
The retired folder's README recorded that it was incomplete and not suitable for audit/backtest. Its contents were placeholders, not usable market history. The directory was removed from the active research branch; this note preserves the reason and inventory.
