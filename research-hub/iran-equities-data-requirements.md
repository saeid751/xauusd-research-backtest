# Iran Equities Data Requirements

**Status:** DATA NEEDED  
**Date:** 2026-12-31  
**Market:** TSE + Farabourse  
**Purpose:** Define exact data needed before any backtest can run

---

## Storage Format

Preferred: Parquet (columnar, fast, compressed)  
Acceptable: CSV (UTF-8, comma-separated)  
Location: `data/iran/` directory

One file per year or one file per symbol. If one file per symbol, name format: `{symbol}.parquet` or `{symbol}.csv`.

---

## Required Fields (Mandatory)

| Field | Type | Description | Source |
|---|---|---|---|
| symbol | string | Stock ticker (e.g., "فولاد", "شپنا") | TSETMC |
| date | date | Trading date (Gregorian YYYY-MM-DD preferred) | TSETMC |
| open | float | Raw open price (Rials) | TSETMC |
| high | float | Raw high price (Rials) | TSETMC |
| low | float | Raw low price (Rials) | TSETMC |
| close | float | Raw close price (Rials) | TSETMC |
| adjusted_close | float | Adjusted close (for returns) | Calculated |
| volume | int64 | Trading volume (shares) | TSETMC |
| trading_value | float | Trading value (Rials) | TSETMC |
| trade_count | int64 | Number of trades | TSETMC |
| real_buy_volume | int64 | Real buyer volume (shares) | TSETMC |
| real_sell_volume | int64 | Real seller volume (shares) | TSETMC |
| real_buyer_count | int64 | Number of real buyers | TSETMC |
| real_seller_count | int64 | Number of real sellers | TSETMC |
| inst_buy_volume | int64 | Institutional buy volume | TSETMC |
| inst_sell_volume | int64 | Institutional sell volume | TSETMC |
| market_cap | float | Market capitalization (Rials) | Calculated |
| free_float_pct | float | Free float percentage | TSETMC/CODAL |
| industry | string | Industry classification | TSETMC |
| buy_queue | bool | Buy queue status (locked) | TSETMC |
| sell_queue | bool | Sell queue status (locked) | TSETMC |

---

## Optional Fields (Valuable)

| Field | Type | Description | Source |
|---|---|---|---|
| first_trade | float | First trade price | TSETMC |
| last_trade | float | Last trade price | TSETMC |
| max_price | float | Max allowed price (daily limit) | TSETMC |
| min_price | float | Min allowed price (daily limit) | TSETMC |
| free_float_shares | int64 | Free float share count | TSETMC/CODAL |
| eps | float | Earnings per share | CODAL |
| pe_ratio | float | P/E ratio | Calculated |
| sales_growth | float | Sales growth % (YoY) | CODAL |
| profit_growth | float | Profit growth % (YoY) | CODAL |
| operating_cashflow | float | Operating cash flow | CODAL |
| debt_ratio | float | Debt ratio | CODAL |
| report_date | date | CODAL report publication date | CODAL |

---

## Index/Reference Data (Mandatory)

| Data | Description | Source |
|---|---|---|
| TEDPIX | Tehran Stock Exchange main index (daily) | TSETMC |
| Equal-weight index | Equal-weight index (daily) | TSETMC/Calculated |
| Industry indices | Daily index for each industry | TSETMC |
| Trading calendar | List of trading days (excluding holidays) | TSETMC |

---

## Historical Coverage Requirements

| Period | Purpose | Priority |
|---|---|---|
| 1390-1396 (2011-2017) | Feature discovery | High |
| 1397-1399 (2018-2020) | Growth conditions | High |
| 1400-1402 (2021-2023) | Validation | High |
| 1403-1404 (2024-2025) | Out-of-sample | High |
| 1405 (2026) | Final test | Medium |

Minimum: 10 years of data (1390-1405).  
Ideal: 15 years (1385-1405) if available.

---

## Data Quality Requirements

Before any backtest, the data must pass these checks:

1. **Completeness:** All trading days present (no gaps except holidays)
2. **No duplicates:** No duplicate (symbol, date) rows
3. **OHLC validity:** high >= low, high >= open, high >= close, low <= open, low <= close
4. **Positive prices:** All prices > 0
5. **Positive volume:** All volumes >= 0
6. **Adjusted prices:** Adjusted close must be consistent with corporate actions
7. **Survivorship:** Include delisted, suspended, renamed symbols
8. **Point-in-time:** Fundamental data must use actual publication dates
9. **Unit consistency:** All monetary values in same unit (Rials or Toman, consistently)
10. **Industry coverage:** All stocks must have industry classification

---

## Questions for Data Provider

1. From what year does historical data start?
2. Do you have real and institutional buy/sell data?
3. Do you have buy/sell queue history?
4. Do you have CODAL information and report publication dates?
5. Is data stored in SQL or CSV/Parquet?
6. What programming language does the team use?
7. How many filters/strategies have been backtested?
8. Does "not profitable" mean rial loss or underperformance vs index/fixed-income?

---

## How to Provide Data

### Option A: Parquet files
Place files in `data/iran/` directory:
- `data/iran/prices.parquet` (all symbols, all dates)
- `data/iran/indices.parquet` (TEDPIX, equal-weight, industry indices)

### Option B: CSV files
Place files in `data/iran/` directory:
- `data/iran/prices.csv`
- `data/iran/indices.csv`

### Option C: Multiple files
- `data/iran/{symbol}.parquet` (one file per symbol)
- `data/iran/indices.parquet`

### Minimum Sample for Testing
Even a small sample (e.g., 10 symbols, 1 year of data) is enough to test the engine structure. Full backtest requires complete historical data.

---

## Next Steps Once Data Is Available

1. Run `python scripts/iran_backtest_engine.py --data-dir data/iran --setup S01`
2. Verify data loads correctly and features compute
3. Implement signal generation for S01
4. Run first backtest and review results
5. Proceed to S02, S03, ... S15
6. Generate summary report of profitable setups
7. Identify profitable stocks based on winning setups
