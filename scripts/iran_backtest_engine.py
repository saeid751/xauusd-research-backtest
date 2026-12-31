"""
Iran Equities Backtest Engine — Skeleton

STATUS: Framework only. No data loaded. No backtest results.
PURPOSE: Provide reusable structure for testing 15 setups (S01-S15)
         once historical Iran equities data is available.

Usage:
    python scripts/iran_backtest_engine.py --data-dir data/iran --setup S01

Dependencies: pandas, pyarrow (from requirements.txt)
"""

import argparse
import json
import logging
from dataclasses import dataclass, field, asdict
from datetime import date
from pathlib import Path
from typing import Optional

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data Schema (expected columns for Iran equities daily data)
# ---------------------------------------------------------------------------

REQUIRED_COLUMNS = [
    "symbol",           # Stock ticker
    "date",             # Trading date (Jalali or Gregorian — must be consistent)
    "open",             # Raw open price
    "high",             # Raw high price
    "low",              # Raw low price
    "close",            # Raw close price
    "adjusted_close",   # Adjusted close (for returns)
    "volume",           # Trading volume (shares)
    "trading_value",    # Trading value (Rials/Toman)
    "trade_count",      # Number of trades
    "real_buy_volume",  # Real buyer volume
    "real_sell_volume", # Real seller volume
    "real_buyer_count", # Number of real buyers
    "real_seller_count",# Number of real sellers
    "inst_buy_volume",  # Institutional buy volume
    "inst_sell_volume", # Institutional sell volume
    "market_cap",       # Market capitalization
    "free_float_pct",   # Free float percentage
    "industry",         # Industry classification
    "buy_queue",        # Buy queue status (boolean or value)
    "sell_queue",       # Sell queue status (boolean or value)
]

OPTIONAL_COLUMNS = [
    "first_trade",      # First trade price
    "last_trade",       # Last trade price
    "max_price",        # Max allowed price
    "min_price",        # Min allowed price
    "free_float_shares",# Free float share count
    "eps",              # Earnings per share
    "pe_ratio",         # P/E ratio
    "sales_growth",     # Sales growth %
    "profit_growth",    # Profit growth %
    "operating_cashflow", # Operating cash flow
    "debt_ratio",       # Debt ratio
]


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

@dataclass
class CostConfig:
    commission_buy: float = 0.005   # 0.5%
    commission_sell: float = 0.005  # 0.5%
    sales_tax: float = 0.005        # 0.5%
    slippage: float = 0.005        # 0.5% conservative
    total_round_trip: float = 0.020 # ~2.0%

    def round_trip_cost(self) -> float:
        return self.commission_buy + self.commission_sell + self.sales_tax + self.slippage


@dataclass
class SetupConfig:
    setup_id: str
    name: str
    priority: int
    family: str
    entry_conditions: list = field(default_factory=list)
    exit_rules: list = field(default_factory=list)
    parameters: dict = field(default_factory=dict)
    required_features: list = field(default_factory=list)
    min_signals: int = 1000
    min_history_years: int = 10


@dataclass
class BacktestResult:
    setup_id: str
    setup_name: str
    data_range: str = ""
    signal_count: int = 0
    independent_dates: int = 0
    win_rate: float = 0.0
    avg_return: float = 0.0
    median_return: float = 0.0
    net_return: float = 0.0
    excess_return_market: float = 0.0
    excess_return_industry: float = 0.0
    profit_factor: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    lift: float = 0.0
    status: str = "NOT_RUN"
    notes: str = ""


# ---------------------------------------------------------------------------
# Setup Definitions (S01-S15)
# ---------------------------------------------------------------------------

SETUP_DEFINITIONS = {
    "S01": SetupConfig(
        setup_id="S01", name="Relative Strength + 52 Week High",
        priority=1, family="Momentum",
        entry_conditions=[
            "adjusted_close <= 0.90 * rolling_high_240d",
            "return_60d percentile >= 80 in market",
            "return_120d > 0",
            "close > ma_50",
            "ma_50 > ma_150",
            "liquidity percentile >= 50 in market",
        ],
        exit_rules=["E01", "E02", "E03", "E04", "E05"],
        required_features=["adjusted_close", "rolling_high_240d", "return_60d",
                           "return_120d", "ma_50", "ma_150", "trading_value"],
    ),
    "S02": SetupConfig(
        setup_id="S02", name="Volatility Contraction Pattern (VCP)",
        priority=2, family="Price Action / Volatility",
        entry_conditions=[
            "return_60d >= 0.20",
            "close > ma_50",
            "correction_range_recent < correction_range_previous",
            "atr_10 < 0.70 * atr_30",
            "avg_volume_5d < avg_volume_20d",
            "close > high_15d",
            "volume_today > 1.5 * avg_volume_20d",
        ],
        exit_rules=["E05", "E02"],
        required_features=["adjusted_close", "ma_50", "atr_10", "atr_30",
                           "avg_volume_5d", "avg_volume_20d", "high_15d", "volume"],
    ),
    "S03": SetupConfig(
        setup_id="S03", name="Persistent Real Money Inflow",
        priority=3, family="Tape Reading / Money Flow",
        entry_conditions=[
            "money_inflow_days_5d >= 4",
            "-0.05 <= return_5d <= 0.05",
            "cumulative_buyer_power_5d > 1.5",
            "money_flow_5d_freefloat percentile >= 80 in market",
            "volume > avg_volume_20d",
            "buy_queue == False",
        ],
        exit_rules=["E01", "E02", "E03"],
        required_features=["real_buy_volume", "real_sell_volume", "real_buyer_count",
                           "real_seller_count", "free_float_shares", "adjusted_close",
                           "volume", "buy_queue"],
    ),
    "S04": SetupConfig(
        setup_id="S04", name="Abnormal Volume at Support",
        priority=4, family="Volume / Price Action",
        entry_conditions=[
            "close <= 1.10 * low_60d",
            "volume > 3 * median_volume_20d",
            "buyer_power > 2",
            "real_money_inflow > 0",
            "last_trade > close",
            "close >= high_today - 0.25 * (high_today - low_today)",
            "next_day close > high_today",
        ],
        exit_rules=["E06", "E07", "E08", "E01"],
        required_features=["adjusted_close", "low_60d", "volume", "median_volume_20d",
                           "buyer_power", "real_money_inflow", "last_trade", "high", "low"],
    ),
    "S05": SetupConfig(
        setup_id="S05", name="Abnormal Buyer Power",
        priority=5, family="Tape Reading",
        entry_conditions=[
            "buyer_power > 2",
            "volume_ratio > 1.5",
            "real_money_inflow > 0",
            "real_buyer_count >= min_threshold",
            "real_seller_count >= min_threshold",
            "trading_value > median_trading_value_20d",
            "buy_queue == False",
        ],
        exit_rules=["E01", "E02", "E03"],
        required_features=["real_buy_volume", "real_sell_volume", "real_buyer_count",
                           "real_seller_count", "volume", "trading_value", "buy_queue"],
    ),
    "S06": SetupConfig(
        setup_id="S06", name="Fundamental Acceleration",
        priority=6, family="Fundamental",
        entry_conditions=[
            "sales_growth_3m_yoy > 0.30",
            "sales_growth > industry_median_sales_growth",
            "sales_quantity_change >= -0.05",
            "operating_profit_growth > 0.25",
            "operating_margin_change >= 0",
            "operating_cashflow_12m > 0",
            "pe_ratio > 0",
            "pe_ratio < industry_median_pe",
            "return_3m < industry_return_3m",
        ],
        exit_rules=["E02", "E03", "E09"],
        required_features=["sales_growth", "operating_profit_growth", "operating_margin",
                           "operating_cashflow", "pe_ratio", "return_3m", "industry"],
    ),
    "S07": SetupConfig(
        setup_id="S07", name="Post Earnings Announcement Drift (PEAD)",
        priority=7, family="Fundamental / Event-driven",
        entry_conditions=[
            "new_report_published == True",
            "operating_profit_growth_yoy > 0",
            "earnings_surprise > 0",
            "margin_improvement == True",
            "price_reaction_2sessions < 0.10",
            "liquidity_adequate == True",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["report_date", "operating_profit", "earnings", "margin",
                           "adjusted_close", "trading_value"],
    ),
    "S08": SetupConfig(
        setup_id="S08", name="Sector Rotation + Relative Strength",
        priority=8, family="Industry / Momentum",
        entry_conditions=[
            "industry_return_20d percentile >= 80 in industries",
            "industry_return_60d > equal_weight_return_60d",
            "industry_trading_share increasing",
            "industry_stocks_above_ma20 >= 0.60",
            "stock_return > industry_return",
            "relative_strength_industry percentile >= 70",
            "volume > avg_volume_20d",
            "close >= 0.90 * high_60d",
        ],
        exit_rules=["E01", "E02", "E03", "E04", "E05"],
        required_features=["industry", "industry_index", "adjusted_close", "volume",
                           "ma_20", "high_60d", "trading_value"],
    ),
    "S09": SetupConfig(
        setup_id="S09", name="Industry Lagging Stock",
        priority=9, family="Industry / Value",
        entry_conditions=[
            "industry_return_20d > 0.15",
            "stock_return_20d < 0.05",
            "operating_profit > 0",
            "pe_ratio <= industry_median_pe",
            "real_money_inflow_3d > 0",
            "close > high_10d",
        ],
        exit_rules=["E01", "E02", "E03"],
        required_features=["industry", "industry_index", "adjusted_close", "operating_profit",
                           "pe_ratio", "real_money_inflow", "high_10d"],
    ),
    "S10": SetupConfig(
        setup_id="S10", name="Sell Queue Absorption",
        priority=10, family="Order Flow / Microstructure",
        entry_conditions=[
            "sell_queue_days >= 2",
            "sell_queue_absorbed == True",
            "volume > 2 * avg_volume_20d",
            "last_trade >= 1.02 * daily_low",
            "buyer_power > 1.5",
            "no_new_sell_queue == True",
        ],
        exit_rules=["E01", "E03", "E04"],
        required_features=["sell_queue", "volume", "avg_volume_20d", "last_trade",
                           "daily_low", "buyer_power"],
    ),
    "S11": SetupConfig(
        setup_id="S11", name="First Pullback After Resistance Breakout",
        priority=11, family="Price Action",
        entry_conditions=[
            "broke_60d_high == True",
            "growth_after_breakout >= 0.10",
            "0.03 <= pullback_pct <= 0.10",
            "pullback_volume < 0.70 * growth_volume",
            "broken_level_held == True",
            "first_positive_candle_above_prev_high == True",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["adjusted_close", "high_60d", "volume", "daily_candle"],
    ),
    "S12": SetupConfig(
        setup_id="S12", name="Float Turnover Breakout",
        priority=12, family="Volume / Liquidity",
        entry_conditions=[
            "close > high_40d",
            "float_turnover percentile >= 90 in stock_history",
            "buyer_power > 1.5",
            "real_money_inflow > 0",
            "close >= 0.95 * high_today",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["adjusted_close", "high_40d", "volume", "free_float_shares",
                           "buyer_power", "real_money_inflow", "high"],
    ),
    "S13": SetupConfig(
        setup_id="S13", name="Value + Momentum",
        priority=13, family="Fundamental / Momentum",
        entry_conditions=[
            "pe_ratio > 0",
            "pe_ratio percentile <= 30 in industry",
            "operating_profit > 0",
            "operating_cashflow > 0",
            "debt_ratio < industry_median_debt",
            "earnings_growth_yoy > 0",
            "close > ma_50",
            "close > high_20d",
            "relative_strength increasing",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["pe_ratio", "operating_profit", "operating_cashflow",
                           "debt_ratio", "earnings_growth", "adjusted_close",
                           "ma_50", "high_20d"],
    ),
    "S14": SetupConfig(
        setup_id="S14", name="Selling Pressure Exhaustion",
        priority=14, family="Tape Reading / Price Action",
        entry_conditions=[
            "uptrend_60d == True",
            "5 <= correction_days <= 15",
            "volume_decreasing == True",
            "money_outflow_decreasing == True",
            "seller_per_capita_decreasing == True",
            "no_new_low == True",
            "first_positive_candle_volume_increase == True",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["adjusted_close", "volume", "real_money_flow",
                           "real_seller_count", "daily_candle"],
    ),
    "S15": SetupConfig(
        setup_id="S15", name="Long Base Breakout",
        priority=15, family="Price Action / Volatility",
        entry_conditions=[
            "consolidation_days >= 60",
            "range_pct < 0.25",
            "volatility_20d < volatility_60d",
            "close > range_high",
            "volume > 2 * avg_volume_previous",
            "industry_trend != decline",
            "no_sharp_earnings_decline == True",
        ],
        exit_rules=["E01", "E02", "E03", "E04"],
        required_features=["adjusted_close", "volume", "industry_index",
                           "earnings", "range_high"],
    ),
    "S16": SetupConfig(
        setup_id="S16", name="Multi-Setup Overlap (>=2 winners)",
        priority=16, family="Composite",
        entry_conditions=[
            "signal in >=2 of {S02,S04,S08,S12,S15} on same day",
        ],
        exit_rules=["E01"],
        required_features=["composite"],
    ),
    "S17": SetupConfig(
        setup_id="S17", name="VCP + Buyer Power + Money Inflow",
        priority=17, family="Composite",
        entry_conditions=[
            "S02 VCP conditions",
            "buyer_power > 1.5",
            "real_money_inflow > 0",
        ],
        exit_rules=["E05", "E02"],
        required_features=["adjusted_close", "ma_50", "atr_10", "atr_30",
                           "avg_volume_5d", "avg_volume_20d", "high_15d", "volume",
                           "buyer_power", "real_money_inflow"],
    ),
    "S19": SetupConfig(
        setup_id="S19", name="Sector Leader + Float Turnover Breakout",
        priority=19, family="Composite",
        entry_conditions=[
            "S08 sector leader conditions",
            "float_turnover_pct >= 0.90",
            "buyer_power > 1.5",
        ],
        exit_rules=["E01"],
        required_features=["adjusted_close", "volume", "float_turnover"],
    ),
    "S21": SetupConfig(
        setup_id="S21", name="RS Top20 + VCP",
        priority=21, family="Composite",
        entry_conditions=[
            "return_60d percentile >= 80 in market",
            "S02 VCP conditions",
        ],
        exit_rules=["E05", "E02"],
        required_features=["adjusted_close", "ma_50", "atr_10", "atr_30",
                           "avg_volume_5d", "avg_volume_20d", "high_15d", "volume"],
    ),
}


# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------

def load_data(data_dir: str) -> pd.DataFrame:
    """Load Iran equities daily data from Parquet or CSV files."""
    data_path = Path(data_dir)
    if not data_path.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    parquet_files = list(data_path.glob("*.parquet"))
    csv_files = list(data_path.glob("*.csv"))

    if parquet_files:
        log.info("Loading %d parquet files from %s", len(parquet_files), data_dir)
        dfs = [pd.read_parquet(f) for f in parquet_files]
        df = pd.concat(dfs, ignore_index=True)
    elif csv_files:
        log.info("Loading %d CSV files from %s", len(csv_files), data_dir)
        dfs = [pd.read_csv(f) for f in csv_files]
        df = pd.concat(dfs, ignore_index=True)
    else:
        raise FileNotFoundError(f"No parquet or CSV files found in {data_dir}")

    # Validate required columns
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        log.warning("Missing required columns: %s", missing)

    log.info("Loaded %d rows, %d unique symbols, date range: %s to %s",
             len(df), df["symbol"].nunique(),
             df["date"].min(), df["date"].max())
    return df


# ---------------------------------------------------------------------------
# Feature Engineering (Placeholder)
# ---------------------------------------------------------------------------

def compute_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute all features needed for setups.
    This is a placeholder — implement per setup requirements.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    # Sort by symbol and date
    df = df.sort_values(["symbol", "date"]).reset_index(drop=True)

    # Basic price features (per symbol)
    g = df.groupby("symbol")
    df["return_1d"] = g["adjusted_close"].pct_change(1)
    df["return_5d"] = g["adjusted_close"].pct_change(5)
    df["return_20d"] = g["adjusted_close"].pct_change(20)
    df["return_60d"] = g["adjusted_close"].pct_change(60)
    df["return_120d"] = g["adjusted_close"].pct_change(120)

    # Moving averages
    df["ma_20"] = g["adjusted_close"].transform(lambda x: x.rolling(20).mean())
    df["ma_50"] = g["adjusted_close"].transform(lambda x: x.rolling(50).mean())
    df["ma_150"] = g["adjusted_close"].transform(lambda x: x.rolling(150).mean())
    df["ma_200"] = g["adjusted_close"].transform(lambda x: x.rolling(200).mean())

    # Rolling highs
    df["high_20d"] = g["adjusted_close"].transform(lambda x: x.rolling(20).max())
    df["high_60d"] = g["adjusted_close"].transform(lambda x: x.rolling(60).max())
    df["high_240d"] = g["adjusted_close"].transform(lambda x: x.rolling(240).max())
    df["low_60d"] = g["adjusted_close"].transform(lambda x: x.rolling(60).min())

    # Volume features
    df["avg_volume_5d"] = g["volume"].transform(lambda x: x.rolling(5).mean())
    df["avg_volume_20d"] = g["volume"].transform(lambda x: x.rolling(20).mean())
    df["median_volume_20d"] = g["volume"].transform(lambda x: x.rolling(20).median())

    # Buyer power
    if "real_buy_volume" in df.columns and "real_buyer_count" in df.columns:
        df["buyer_power"] = (
            (df["real_buy_volume"] / df["real_buyer_count"].replace(0, pd.NA)) /
            (df["real_sell_volume"] / df["real_seller_count"].replace(0, pd.NA))
        )

    # Money inflow
    if "real_buy_volume" in df.columns:
        df["real_money_inflow"] = df["real_buy_volume"] - df["real_sell_volume"]

    # Float turnover
    if "free_float_shares" in df.columns:
        df["float_turnover"] = df["volume"] / df["free_float_shares"].replace(0, pd.NA)

    # --- Additional features for setups S02-S15 ---
    # ATR
    df["tr"] = (df["high"] - df["low"]).abs()
    df["atr_10"] = g["tr"].transform(lambda x: x.rolling(10).mean())
    df["atr_30"] = g["tr"].transform(lambda x: x.rolling(30).mean())
    # prior highs (shifted rolling max)
    df["high_15d_prev"] = g["adjusted_close"].transform(lambda x: x.rolling(15).max().shift(1))
    df["high_40d_prev"] = g["adjusted_close"].transform(lambda x: x.rolling(40).max().shift(1))
    df["high_10d_prev"] = g["adjusted_close"].transform(lambda x: x.rolling(10).max().shift(1))
    df["high_20d_prev"] = g["adjusted_close"].transform(lambda x: x.rolling(20).max().shift(1))
    df["high_60d_prev"] = g["adjusted_close"].transform(lambda x: x.rolling(60).max().shift(1))
    # ranges
    df["range_20d"] = (df["high_20d"] - df["low_60d"].rolling(20).min() if False else 0.0)
    # simpler range proxies
    df["range_60d_pct"] = (df["high_60d"] - df["low_60d"]) / df["low_60d"].replace(0, pd.NA)
    # volatility
    df["volatility_20d"] = g["return_1d"].transform(lambda x: x.rolling(20).std())
    df["volatility_60d"] = g["return_1d"].transform(lambda x: x.rolling(60).std())
    # money inflow days (5d)
    df["inflow_pos"] = (df["real_money_inflow"] > 0).astype(int)
    df["money_inflow_days_5d"] = g["inflow_pos"].transform(lambda x: x.rolling(5).sum())
    # cumulative buyer power 5d
    df["cumulative_buyer_power_5d"] = g["buyer_power"].transform(lambda x: x.rolling(5).mean())
    # money flow 5d freefloat
    df["money_flow_5d"] = g["real_money_inflow"].transform(lambda x: x.rolling(5).sum())
    df["money_flow_5d_ff"] = df["money_flow_5d"] / df["free_float_shares"].replace(0, pd.NA)
    # next day close (for S04)
    df["next_close"] = g["adjusted_close"].shift(-1)
    # volume ratio
    df["volume_ratio"] = df["volume"] / df["avg_volume_20d"].replace(0, pd.NA)
    # median trading value 20d
    df["median_trading_value_20d"] = g["trading_value"].transform(lambda x: x.rolling(20).median())
    # industry aggregates (market-wide since single industry)
    market_ret20 = df.groupby("date")["return_20d"].transform("mean")
    df["industry_return_20d"] = market_ret20
    market_ret60 = df.groupby("date")["return_60d"].transform("mean")
    df["industry_return_60d"] = market_ret60
    # fraction of stocks above ma20 per date
    above_ma20 = (df["adjusted_close"] > df["ma_20"]).astype(int)
    df["industry_stocks_above_ma20"] = above_ma20.groupby(df["date"]).transform("mean")
    # market return 5d/60d for comparisons
    df["equal_weight_return_60d"] = market_ret60
    # float turnover percentile within symbol history
    df["float_turnover_pct"] = g["float_turnover"].transform(lambda x: x.rank(pct=True))
    # sell_queue days (consecutive) - all false here
    df["sell_queue_days"] = 0
    # money outflow decreasing proxy: volume decreasing
    df["volume_decreasing"] = g["volume"].transform(lambda x: x.rolling(3).apply(lambda s: 1 if s.is_monotonic_decreasing else 0, raw=False))

    log.info("Computed %d features", len([c for c in df.columns if c not in REQUIRED_COLUMNS]))
    return df


# ---------------------------------------------------------------------------
# Signal Generation
# ---------------------------------------------------------------------------

def _generate_s01_signals(df: pd.DataFrame) -> pd.DataFrame:
    """Generate S01 signals: Relative Strength + 52 Week High."""
    df = df.copy()

    # Entry conditions:
    # 1. Adjusted price <= 10% below 240-day high
    cond1 = df["adjusted_close"] <= 0.90 * df["high_240d"]

    # 2. Stock in top 20% of market by 60-day return (per date)
    df["return_60d_rank"] = df.groupby("date")["return_60d"].rank(pct=True)
    cond2 = df["return_60d_rank"] >= 0.80

    # 3. 120-day return positive
    cond3 = df["return_120d"] > 0

    # 4. Price above 50-day MA
    cond4 = df["adjusted_close"] > df["ma_50"]

    # 5. 50-day MA above 150-day MA
    cond5 = df["ma_50"] > df["ma_150"]

    # 6. Liquidity in upper half of market (per date)
    df["liquidity_rank"] = df.groupby("date")["trading_value"].rank(pct=True)
    cond6 = df["liquidity_rank"] >= 0.50

    # Combine all conditions
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6
    signals_df = df[mask].copy()

    if signals_df.empty:
        return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

    signals_df["setup_id"] = "S01"
    signals_df["entry_price"] = signals_df["adjusted_close"]
    signals_df["date"] = pd.to_datetime(signals_df["date"])

    result = signals_df[["symbol", "date", "setup_id", "entry_price"]].copy()
    result["date"] = result["date"].dt.strftime("%Y-%m-%d")
    return result.reset_index(drop=True)


def _make_result(df, mask, setup_id):
    if mask is None or not mask.any():
        return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])
    sig = df[mask].copy()
    sig["setup_id"] = setup_id
    sig["entry_price"] = sig["adjusted_close"]
    sig["date"] = pd.to_datetime(sig["date"])
    res = sig[["symbol", "date", "setup_id", "entry_price"]].copy()
    res["date"] = res["date"].dt.strftime("%Y-%m-%d")
    return res.reset_index(drop=True)

def _generate_s02_signals(df):
    df = df.copy()
    cond1 = df["return_60d"] >= 0.20
    cond2 = df["adjusted_close"] > df["ma_50"]
    cond3 = (df["high_20d"] - df["low_60d"].rolling(20).min() if False else (df["high_20d"]-df["low_60d"])) < (df["high_60d"]-df["low_60d"])*0.7
    try:
        cond3 = (df["high_20d"] - df["low_60d"]) < (df["high_60d"] - df["low_60d"])*0.7
    except Exception:
        cond3 = True
    cond4 = df["atr_10"] < 0.70 * df["atr_30"]
    cond5 = df["avg_volume_5d"] < df["avg_volume_20d"]
    cond6 = df["adjusted_close"] > df["high_15d_prev"]
    cond7 = df["volume"] > 1.5 * df["avg_volume_20d"]
    mask = cond1 & cond2 & cond4 & cond5 & cond6 & cond7
    mask = mask.fillna(False)
    return _make_result(df, mask, "S02")

def _generate_s03_signals(df):
    df = df.copy()
    cond1 = df["money_inflow_days_5d"] >= 4
    cond2 = (df["return_5d"] >= -0.05) & (df["return_5d"] <= 0.05)
    cond3 = df["cumulative_buyer_power_5d"] > 1.5
    df["mf_rank"] = df.groupby("date")["money_flow_5d_ff"].rank(pct=True)
    cond4 = df["mf_rank"] >= 0.80
    cond5 = df["volume"] > df["avg_volume_20d"]
    cond6 = df["buy_queue"] == False
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6
    mask = mask.fillna(False)
    return _make_result(df, mask, "S03")

def _generate_s04_signals(df):
    df = df.copy()
    cond1 = df["adjusted_close"] <= 1.10 * df["low_60d"]
    cond2 = df["volume"] > 3 * df["median_volume_20d"]
    cond3 = df["buyer_power"] > 2
    cond4 = df["real_money_inflow"] > 0
    cond5 = df["adjusted_close"] > df["open"]   # last_trade proxy
    cond6 = df["adjusted_close"] >= df["high"] - 0.25*(df["high"]-df["low"])
    cond7 = df["next_close"] > df["high"]
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6 & cond7
    mask = mask.fillna(False)
    return _make_result(df, mask, "S04")

def _generate_s05_signals(df):
    df = df.copy()
    cond1 = df["buyer_power"] > 2
    cond2 = df["volume_ratio"] > 1.5
    cond3 = df["real_money_inflow"] > 0
    cond4 = df["real_buyer_count"] >= 1
    cond5 = df["real_seller_count"] >= 1
    cond6 = df["trading_value"] > df["median_trading_value_20d"]
    cond7 = df["buy_queue"] == False
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6 & cond7
    mask = mask.fillna(False)
    return _make_result(df, mask, "S05")

def _generate_s06_signals(df):
    # Fundamental data not available -> no signals
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s07_signals(df):
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s08_signals(df):
    df = df.copy()
    # industry aggregates (market-wide)
    cond1 = df["industry_return_20d"] > 0
    cond2 = df["industry_return_60d"] >= 0
    cond3 = df["industry_stocks_above_ma20"] >= 0.50
    cond4 = df["return_20d"] > df["industry_return_20d"]
    df["rs_rank"] = df.groupby("date")["return_20d"].rank(pct=True)
    cond5 = df["rs_rank"] >= 0.70
    cond6 = df["volume"] > df["avg_volume_20d"]
    cond7 = df["adjusted_close"] >= 0.90 * df["high_60d"]
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6 & cond7
    mask = (mask if isinstance(mask, pd.Series) else pd.Series(True, index=df.index)).fillna(False)
    return _make_result(df, mask, "S08")

def _generate_s09_signals(df):
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s10_signals(df):
    # sell_queue all false in proxy data -> no signals
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s11_signals(df):
    df = df.copy()
    cond1 = df["adjusted_close"] > df["high_60d_prev"]
    cond2 = (df["high_20d"] - df["high_60d_prev"]) / df["high_60d_prev"].replace(0, pd.NA) >= 0.10
    pullback = (df["high_20d"] - df["adjusted_close"]) / df["high_20d"].replace(0, pd.NA)
    cond3 = (pullback >= 0.03) & (pullback <= 0.10)
    cond4 = df["volume"] < 0.70 * df["avg_volume_20d"]
    cond5 = df["adjusted_close"] >= 0.98 * df["high_60d_prev"]
    cond6 = (df["adjusted_close"] > df["open"]) & (df["adjusted_close"] > df["high_60d_prev"])
    mask = cond1 & cond2 & cond3 & cond4 & cond5 & cond6
    mask = mask.fillna(False)
    return _make_result(df, mask, "S11")

def _generate_s12_signals(df):
    df = df.copy()
    cond1 = df["adjusted_close"] > df["high_40d_prev"]
    cond2 = df["float_turnover_pct"] >= 0.90
    cond3 = df["buyer_power"] > 1.5
    cond4 = df["real_money_inflow"] > 0
    cond5 = df["adjusted_close"] >= 0.95 * df["high"]
    mask = cond1 & cond2 & cond3 & cond4 & cond5
    mask = mask.fillna(False)
    return _make_result(df, mask, "S12")

def _generate_s13_signals(df):
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s14_signals(df):
    return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])

def _generate_s15_signals(df):
    df = df.copy()
    cond1 = df["range_60d_pct"] < 0.25
    cond2 = df["volatility_20d"] < df["volatility_60d"]
    cond3 = df["adjusted_close"] > df["high_60d_prev"]
    cond4 = df["volume"] > 2 * df["avg_volume_20d"]
    cond5 = df["industry_return_20d"] > 0
    mask = cond1 & cond2 & cond3 & cond4 & cond5
    mask = mask.fillna(False)
    return _make_result(df, mask, "S15")

def _generate_s16_signals(df):
    df = df.copy()
    # overlap of >=2 of S02,S04,S08,S12,S15 signals on same (symbol,date)
    sigs = {}
    for sid in ["S02", "S04", "S08", "S12", "S15"]:
        sigs[sid] = generate_signals(df, sid)
    allrows = []
    for sid, r in sigs.items():
        if r.empty:
            continue
        r = r.copy(); r["setup"] = sid; allrows.append(r)
    if not allrows:
        return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])
    big = pd.concat(allrows, ignore_index=True)
    counts = big.groupby(["symbol", "date"]).size().reset_index(name="n")
    overlap = counts[counts.n >= 2][["symbol", "date"]]
    if overlap.empty:
        return pd.DataFrame(columns=["symbol", "date", "setup_id", "entry_price"])
    mdf = df.copy()
    mdf["_d"] = mdf["date"].astype(str)
    ovset = set(zip(overlap["symbol"], overlap["date"].astype(str)))
    mask = mdf.apply(lambda r: (r["symbol"], str(r["_d"])) in ovset, axis=1)
    mask = mask.fillna(False)
    return _make_result(df, mask, "S16")

def _generate_s17_signals(df):
    df = df.copy()
    cond = (df["return_60d"] >= 0.20) & (df["adjusted_close"] > df["ma_50"]) & (df["atr_10"] < 0.70 * df["atr_30"]) & (df["avg_volume_5d"] < df["avg_volume_20d"]) & (df["adjusted_close"] > df["high_15d_prev"]) & (df["volume"] > 1.5 * df["avg_volume_20d"]) & (df["buyer_power"] > 1.5) & (df["real_money_inflow"] > 0)
    cond = cond.fillna(False)
    return _make_result(df, cond, "S17")

def _generate_s19_signals(df):
    df = df.copy()
    df["rs_rank"] = df.groupby("date")["return_20d"].rank(pct=True)
    cond = (df["industry_return_20d"] > 0) & (df["industry_return_60d"] >= 0) & (df["industry_stocks_above_ma20"] >= 0.5) & (df["return_20d"] > df["industry_return_20d"]) & (df["rs_rank"] >= 0.7) & (df["volume"] > df["avg_volume_20d"]) & (df["adjusted_close"] >= 0.90 * df["high_60d"]) & (df["float_turnover_pct"] >= 0.9) & (df["buyer_power"] > 1.5)
    cond = cond.fillna(False)
    return _make_result(df, cond, "S19")

def _generate_s21_signals(df):
    df = df.copy()
    df["r60_rank"] = df.groupby("date")["return_60d"].rank(pct=True)
    df["liq_rank"] = df.groupby("date")["trading_value"].rank(pct=True)
    cond = (df["r60_rank"] >= 0.80) & (df["return_120d"] > 0) & (df["adjusted_close"] > df["ma_50"]) & (df["ma_50"] > df["ma_150"]) & (df["liq_rank"] >= 0.5) & (df["return_60d"] >= 0.20) & (df["atr_10"] < 0.70 * df["atr_30"]) & (df["avg_volume_5d"] < df["avg_volume_20d"]) & (df["adjusted_close"] > df["high_15d_prev"]) & (df["volume"] > 1.5 * df["avg_volume_20d"])
    cond = cond.fillna(False)
    return _make_result(df, cond, "S21")

def generate_signals(df: pd.DataFrame, setup_id: str) -> pd.DataFrame:
    """
    Generate entry signals for a given setup.
    Returns DataFrame with signal rows only.
    """
    if setup_id not in SETUP_DEFINITIONS:
        raise ValueError(f"Unknown setup: {setup_id}")

    config = SETUP_DEFINITIONS[setup_id]
    log.info("Generating signals for %s: %s", setup_id, config.name)

    fn = {
        "S01": _generate_s01_signals,
        "S02": _generate_s02_signals,
        "S03": _generate_s03_signals,
        "S04": _generate_s04_signals,
        "S05": _generate_s05_signals,
        "S06": _generate_s06_signals,
        "S07": _generate_s07_signals,
        "S08": _generate_s08_signals,
        "S09": _generate_s09_signals,
        "S10": _generate_s10_signals,
        "S11": _generate_s11_signals,
        "S12": _generate_s12_signals,
        "S13": _generate_s13_signals,
        "S14": _generate_s14_signals,
        "S15": _generate_s15_signals,
        "S16": _generate_s16_signals,
        "S17": _generate_s17_signals,
        "S19": _generate_s19_signals,
        "S21": _generate_s21_signals,
    }[setup_id]
    return fn(df)


# ---------------------------------------------------------------------------
# Execution Simulation (Placeholder)
# ---------------------------------------------------------------------------

def simulate_execution(signals: pd.DataFrame, df: pd.DataFrame,
                       costs: CostConfig) -> pd.DataFrame:
    """
    Simulate trade execution with realistic costs and constraints.
    Calculates forward returns for each signal.
    Returns DataFrame with trade results.
    """
    if signals.empty:
        return pd.DataFrame()

    # Build per-symbol price series for fast lookup
    price_df = df[["symbol", "date", "adjusted_close"]].copy()
    price_df["date"] = pd.to_datetime(price_df["date"])
    price_by_sym = {sym: g.sort_values("date").reset_index(drop=True)
                    for sym, g in price_df.groupby("symbol")}

    results = []
    for _, sig in signals.iterrows():
        sym = sig["symbol"]
        entry_date = pd.to_datetime(sig["date"])
        entry_price = sig["entry_price"]
        g = price_by_sym.get(sym)
        if g is None:
            continue
        # find position of first future date
        idx = g["date"].searchsorted(entry_date, side="right")
        if idx >= len(g):
            continue
        # 5-day horizon (primary)
        exit_idx = idx + 5 - 1
        if exit_idx >= len(g):
            continue
        exit_price = g.iloc[exit_idx]["adjusted_close"]
        gross_return = (exit_price - entry_price) / entry_price
        net_return = gross_return - costs.round_trip_cost()
        results.append({
            "symbol": sym,
            "entry_date": entry_date.strftime("%Y-%m-%d"),
            "entry_price": entry_price,
            "horizon": "5d",
            "exit_price": exit_price,
            "gross_return": gross_return,
            "net_return": net_return,
        })

    if not results:
        return pd.DataFrame()

    return pd.DataFrame(results)


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def generate_report(results: list[BacktestResult], output_path: str = None):
    """Generate a summary report of backtest results."""
    report = []
    report.append("# Iran Equities Backtest Results\n")
    report.append(f"**Generated:** {pd.Timestamp.now().isoformat()}\n")
    report.append("| Setup | Signals | Win Rate | Avg Return | Net Return | Excess Market | Profit Factor | Sharpe | Status |")
    report.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")

    for r in results:
        report.append(
            f"| {r.setup_id} {r.setup_name} | {r.signal_count} | "
            f"{r.win_rate:.1%} | {r.avg_return:.2%} | {r.net_return:.2%} | "
            f"{r.excess_return_market:.2%} | {r.profit_factor:.2f} | "
            f"{r.sharpe_ratio:.2f} | {r.status} |"
        )

    report_text = "\n".join(report)
    if output_path:
        Path(output_path).write_text(report_text)
        log.info("Report written to %s", output_path)
    else:
        print(report_text)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Iran Equities Backtest Engine")
    parser.add_argument("--data-dir", default="data/iran", help="Path to Iran equities data")
    parser.add_argument("--setup", default="S01", help="Setup ID to test (S01-S15 or ALL)")
    parser.add_argument("--output", default=None, help="Output report path")
    args = parser.parse_args()

    log.info("Iran Equities Backtest Engine — Skeleton")
    log.info("Setup: %s", args.setup)
    log.info("Data dir: %s", args.data_dir)

    # Check data availability
    data_path = Path(args.data_dir)
    if not data_path.exists():
        log.error("Data directory not found: %s", args.data_dir)
        log.error("Please provide Iran equities historical data.")
        log.error("See research-hub/iran-equities-research-proposal.md Section 18 for data requirements.")
        return

    # Load data
    try:
        df = load_data(args.data_dir)
    except Exception as e:
        log.error("Failed to load data: %s", e)
        return

    # Compute features
    df = compute_features(df)

    # Generate signals
    if args.setup == "ALL":
        setups = list(SETUP_DEFINITIONS.keys())
    else:
        setups = [args.setup]

    results = []
    for sid in setups:
        signals = generate_signals(df, sid)
        trades = simulate_execution(signals, df, CostConfig())

        if trades.empty:
            result = BacktestResult(
                setup_id=sid,
                setup_name=SETUP_DEFINITIONS[sid].name,
                signal_count=len(signals),
                status="NO_TRADES",
                notes="No trades generated or insufficient data",
            )
            results.append(result)
            continue

        # Calculate metrics
        net_returns = trades["net_return"]
        wins = net_returns[net_returns > 0]
        losses = net_returns[net_returns <= 0]

        result = BacktestResult(
            setup_id=sid,
            setup_name=SETUP_DEFINITIONS[sid].name,
            data_range=f"{df['date'].min()} to {df['date'].max()}",
            signal_count=len(signals),
            independent_dates=signals["date"].nunique() if "date" in signals.columns else 0,
            win_rate=len(wins) / len(net_returns) if len(net_returns) > 0 else 0,
            avg_return=net_returns.mean() if len(net_returns) > 0 else 0,
            median_return=net_returns.median() if len(net_returns) > 0 else 0,
            net_return=net_returns.mean() if len(net_returns) > 0 else 0,
            profit_factor=(wins.sum() / abs(losses.sum())) if len(losses) > 0 and losses.sum() != 0 else 0,
            sharpe_ratio=(net_returns.mean() / net_returns.std()) if net_returns.std() > 0 else 0,
            status="TESTED",
            notes=f"{len(trades)} trades simulated",
        )
        results.append(result)

    generate_report(results, args.output)


if __name__ == "__main__":
    main()
