# PD-00 Foundation — Existing Data Inventory

**Status:** IN_PROGRESS — read-only data-location discovery. No pattern mining or profitability claims have been run.

## Why this first step exists

The current GitHub `main` branch is not a complete candle archive:
- `data/xauusd/2025/01/` contains a 20-row sample CSV; the Bid and Ask files currently have identical content and Git blob SHA.
- `data/xauusd/manifest.csv` describes March–November 2026 monthly data, but the corresponding candle files are not committed in that directory.
- `data/xauusd/2026-12/` currently contains a manifest only.

The full historical archive may still exist in the user's local/Freebuff/Kaggle workspace. This step does not assume it is missing; it only inventories the location supplied at runtime.

## First executable

`scripts/pd00_inventory.py` inventories existing CSV, Parquet, Feather, and JSON files:
- read-only; no download, rename, delete, or source-file rewrite;
- reads CSV headers, not all candle rows, by default;
- does not calculate hashes or row counts unless explicitly requested;
- identifies likely timeframe and Bid/Ask side from path or filename;
- reports file count, file size, directory grouping, and OHLC/timestamp header presence.

Run from the repository root:

```bash
python scripts/pd00_inventory.py --root /absolute/path/to/existing/data/root --json
```

For a Kaggle-mounted input dataset, use its existing mount root (commonly `/kaggle/input`) as `--root`. Do not download or copy data merely to run this inventory.

Optional full CSV row counting and SHA-256 are deliberately separate, potentially expensive operations:

```bash
python scripts/pd00_inventory.py --root /absolute/path/to/existing/data/root --count-rows --sha256 --json
```

Do not enable those options on a large archive until the lightweight inventory confirms the correct root and file set.

## Next gate

1. Run the lightweight inventory against the existing data workspace.
2. Review file paths, sizes, headers, timeframes, and Bid/Ask separation.
3. Identify the canonical raw M1 source and any existing derived timeframes.
4. Only then implement the line-series and candle-feature exporter. Raw OHLC remains immutable; line Close/High/Low series are derived views.
5. Keep each timeframe independent and do not bridge missing intervals. Pivot confirmation time must be later than pivot occurrence time to prevent look-ahead.

## Validation

The inventory script has two synthetic unit tests:
- detects Bid/Ask, M1, OHLC headers, and a JSON manifest;
- verifies a missing root is not created.
Both passed in the development runtime. These tests do not validate the user's real archive.
