import unittest
import numpy as np
import pandas as pd
import tempfile
import zipfile
from pathlib import Path

from crypto_backtest_engine import (
    resample_ohlcv, resample_coinm_ohlcv, ema_crossover_backtest, load_binance_zip
)

def sample_bars(n=120):
    idx = pd.date_range("2025-01-01", periods=n, freq="5min", tz="UTC")
    x = np.arange(n, dtype=float)
    close = 100 + 0.03*x + 1.5*np.sin(x/5.0)
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.2
    low = np.minimum(open_, close) - 0.2
    return pd.DataFrame({
        "open":open_, "high":high, "low":low, "close":close,
        "volume":np.ones(n), "quote_asset_volume":close,
        "number_of_trades":np.ones(n),
        "taker_buy_base_asset_volume":np.full(n,0.5),
        "taker_buy_quote_asset_volume":close*0.5,
    }, index=idx)

class EngineTests(unittest.TestCase):
    def test_resample_ohlc_and_volume(self):
        x=sample_bars(10)
        y=resample_ohlcv(x,"10min")
        self.assertEqual(len(y),5)
        self.assertAlmostEqual(y.iloc[0]["open"],x.iloc[0]["open"])
        self.assertAlmostEqual(y.iloc[0]["close"],x.iloc[1]["close"])
        self.assertAlmostEqual(y.iloc[0]["volume"],2.0)

    def test_next_bar_execution_and_trade_structure(self):
        x=sample_bars()
        result=ema_crossover_backtest(x,fast=3,slow=8,fee_bps_per_side=0,slippage_bps_per_side=0)
        self.assertGreater(result["trades"],0)
        first=result["trades_detail"][0]
        self.assertIn(first["direction"],{"long","short"})
        self.assertNotEqual(first["entry_time"],first["exit_time"])

    def test_signal_is_executed_only_on_next_bar(self):
        x=sample_bars()
        fast=x["close"].ewm(span=3,adjust=False,min_periods=3).mean()
        slow=x["close"].ewm(span=8,adjust=False,min_periods=8).mean()
        first_signal=int(np.flatnonzero((fast>slow).fillna(False).to_numpy())[0])
        result=ema_crossover_backtest(x,fast=3,slow=8,fee_bps_per_side=0,slippage_bps_per_side=0)
        self.assertEqual(result["trades_detail"][0]["entry_time"],x.index[first_signal+1].isoformat())

    def test_costs_never_improve_trade_net_return(self):
        x=sample_bars()
        free=ema_crossover_backtest(x,fast=3,slow=8,fee_bps_per_side=0,slippage_bps_per_side=0)
        costly=ema_crossover_backtest(x,fast=3,slow=8,fee_bps_per_side=5,slippage_bps_per_side=3)
        self.assertEqual(free["trades"],costly["trades"])
        self.assertLessEqual(costly["net_return_pct"],free["net_return_pct"])

    def test_shorting_switch(self):
        x=sample_bars()
        long_only=ema_crossover_backtest(x,fast=3,slow=8,allow_short=False)
        long_short=ema_crossover_backtest(x,fast=3,slow=8,allow_short=True)
        self.assertTrue(all(t["direction"]=="long" for t in long_only["trades_detail"]))
        self.assertTrue(all(t["direction"] in {"long","short"} for t in long_short["trades_detail"]))

    def test_coinm_daily_kline_archive_schema_and_volume_semantics(self):
        from scripts.crypto.coinm_kline_validation import COINM_COLUMNS
        day = "2025-01-02"
        idx = pd.date_range(day, periods=1440, freq="min", tz="UTC")
        open_ms = idx.astype("int64") // 1_000_000
        frame = pd.DataFrame({
            "open_time": open_ms,
            "open": 100.0, "high": 100.5, "low": 99.5, "close": 100.1,
            "volume_contracts": 10.0, "close_time": open_ms + 59999,
            "base_asset_volume": 0.02, "number_of_trades": 1,
            "taker_buy_volume_contracts": 6.0,
            "taker_buy_base_asset_volume": 0.012, "ignore": 0,
        }, columns=COINM_COLUMNS)
        csv_bytes = frame.to_csv(index=False, header=False).encode("utf-8")
        with tempfile.TemporaryDirectory() as temp_dir:
            archive = Path(temp_dir) / f"BTCUSD_PERP-1m-{day}.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(f"BTCUSD_PERP-1m-{day}.csv", csv_bytes)
            loaded = load_binance_zip(archive, market="cm_futures", expected_day=day)
        self.assertEqual(len(loaded), 1440)
        self.assertEqual(loaded.attrs["market"], "cm_futures")
        self.assertIn("volume_contracts", loaded.columns)
        self.assertNotIn("quote_asset_volume", loaded.columns)
        self.assertEqual(str(loaded.index[0]), "2025-01-02 00:00:00+00:00")
        self.assertEqual(str(loaded.index[-1]), "2025-01-02 23:59:00+00:00")
        bars = resample_coinm_ohlcv(loaded, "5min")
        self.assertEqual(len(bars), 288)
        self.assertAlmostEqual(bars.iloc[0]["volume_contracts"], 50.0)
        self.assertAlmostEqual(bars.iloc[0]["base_asset_volume"], 0.1)
        with self.assertRaises(NotImplementedError):
            resample_ohlcv(loaded, "5min")
        with self.assertRaises(NotImplementedError):
            ema_crossover_backtest(bars, fast=9, slow=21)

    def test_reject_bad_parameters(self):
        x=sample_bars()
        with self.assertRaises(ValueError):
            ema_crossover_backtest(x,fast=10,slow=5)
        with self.assertRaises(ValueError):
            ema_crossover_backtest(x,fast=3,slow=8,fee_bps_per_side=-1)

if __name__=="__main__":
    unittest.main()
