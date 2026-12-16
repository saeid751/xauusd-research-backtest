import io
import tempfile
import unittest
import zipfile
from datetime import date

import pandas as pd

from scripts.crypto.coinm_kline_validation import (
    COINM_COLUMNS, coinm_inverse_pnl_base_asset, load_coinm_zip,
    validate_coinm_frame,
)

DAY = date(2024, 12, 31)
START_MS = 1735603200000

def valid_frame(rows=1440):
    i = range(rows)
    opens = [START_MS + n * 60_000 for n in i]
    return pd.DataFrame({
        "open_time": opens,
        "open": [50000.0] * rows,
        "high": [50100.0] * rows,
        "low": [49900.0] * rows,
        "close": [50050.0] * rows,
        "volume_contracts": [10.0] * rows,
        "close_time": [x + 59_999 for x in opens],
        "base_asset_volume": [0.02] * rows,
        "number_of_trades": [12] * rows,
        "taker_buy_volume_contracts": [6.0] * rows,
        "taker_buy_base_asset_volume": [0.012] * rows,
        "ignore": [0] * rows,
    }, columns=COINM_COLUMNS)

class CoinMTests(unittest.TestCase):
    def test_full_day_coinm_schema_passes(self):
        frame, info = validate_coinm_frame(valid_frame(), DAY)
        self.assertEqual(len(frame), 1440)
        self.assertEqual(info["missing_minutes"], 0)
        self.assertEqual(info["timestamp_unit"], "ms")
        self.assertIn("volume_contracts", frame.columns)
        self.assertNotIn("quote_asset_volume", frame.columns)

    def test_incomplete_day_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing minutes"):
            validate_coinm_frame(valid_frame(1439), DAY)

    def test_taker_contract_volume_cannot_exceed_total(self):
        frame = valid_frame()
        frame.loc[0, "taker_buy_volume_contracts"] = 10.1
        with self.assertRaisesRegex(ValueError, "contract volume"):
            validate_coinm_frame(frame, DAY)

    def test_taker_base_volume_cannot_exceed_total(self):
        frame = valid_frame()
        frame.loc[0, "taker_buy_base_asset_volume"] = 0.021
        with self.assertRaisesRegex(ValueError, "base volume"):
            validate_coinm_frame(frame, DAY)

    def test_nonfinite_value_is_rejected(self):
        frame = valid_frame()
        frame.loc[0, "high"] = float("inf")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            validate_coinm_frame(frame, DAY)

    def test_headerless_zip_loads_and_checks_crc(self):
        frame = valid_frame()
        payload = frame.to_csv(index=False, header=False).encode("utf-8")
        with tempfile.TemporaryDirectory() as td:
            path = f"{td}/BTCUSD_PERP-1m-2024-12-31.zip"
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("BTCUSD_PERP-1m-2024-12-31.csv", payload)
            loaded, info = load_coinm_zip(path, DAY)
        self.assertEqual(len(loaded), 1440)
        self.assertEqual(info["zip_crc"], "PASS")
        self.assertEqual(info["header_present"], False)

    def test_headered_zip_loads_official_field_names(self):
        frame = valid_frame().rename(columns={
            "volume_contracts": "Volume",
            "base_asset_volume": "Base asset volume",
            "number_of_trades": "Number of trades",
            "taker_buy_volume_contracts": "Taker buy volume",
            "taker_buy_base_asset_volume": "Taker buy base asset volume",
        })
        payload = frame.to_csv(index=False).encode("utf-8")
        with tempfile.TemporaryDirectory() as td:
            path = f"{td}/BTCUSD_PERP-1m-2024-12-31.zip"
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("BTCUSD_PERP-1m-2024-12-31.csv", payload)
            loaded, info = load_coinm_zip(path, DAY)
        self.assertEqual(len(loaded), 1440)
        self.assertTrue(info["header_present"])

    def test_headered_zip_accepts_binance_vision_coinm_volume_aliases(self):
        # The observed Binance Vision COIN-M file labels field 7/10 with
        # quote_* names, but COIN-M's official positional schema defines them
        # as base-asset volume fields. This mapping must remain COIN-M-only.
        frame = valid_frame().rename(columns={
            "volume_contracts": "Volume",
            "base_asset_volume": "Quote volume",
            "number_of_trades": "Count",
            "taker_buy_volume_contracts": "Taker buy volume",
            "taker_buy_base_asset_volume": "Taker buy quote volume",
        })
        payload = frame.to_csv(index=False).encode("utf-8")
        with tempfile.TemporaryDirectory() as td:
            path = f"{td}/BTCUSD_PERP-1m-2024-12-31.zip"
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("BTCUSD_PERP-1m-2024-12-31.csv", payload)
            loaded, info = load_coinm_zip(path, DAY)
        self.assertEqual(len(loaded), 1440)
        self.assertTrue(info["header_present"])
        self.assertIn("base_asset_volume", loaded.columns)
        self.assertIn("taker_buy_base_asset_volume", loaded.columns)
        self.assertAlmostEqual(loaded.iloc[0]["base_asset_volume"], 0.02)
        self.assertAlmostEqual(loaded.iloc[0]["taker_buy_base_asset_volume"], 0.012)

    def test_coinm_inverse_pnl_matches_binance_example(self):
        # 100 contracts * USD 100 face value, BTC price 50,000 -> 55,000.
        pnl = coinm_inverse_pnl_base_asset(50_000, 55_000, 100, 100, +1)
        self.assertAlmostEqual(pnl, 0.01818181818181818, places=12)

    def test_short_inverse_pnl_is_positive_when_price_falls(self):
        pnl = coinm_inverse_pnl_base_asset(50_000, 45_500, 100, 100, -1)
        self.assertGreater(pnl, 0)
        self.assertAlmostEqual(pnl, 0.01978021978021978, places=12)

    def test_invalid_contract_multiplier_is_rejected(self):
        with self.assertRaises(ValueError):
            coinm_inverse_pnl_base_asset(50_000, 55_000, 100, 0, +1)

if __name__ == "__main__":
    unittest.main()
