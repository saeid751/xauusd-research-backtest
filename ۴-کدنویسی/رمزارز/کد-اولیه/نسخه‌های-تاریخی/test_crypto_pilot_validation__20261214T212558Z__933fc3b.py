import unittest
from datetime import date

import pandas as pd

from scripts.crypto.pilot_binance_m1_daily import COLUMNS, source_path, validate_kline_frame


class BinanceKlineValidationTests(unittest.TestCase):
    def valid_frame(self):
        open_time = 1735603200000  # 2024-12-31 00:00:00 UTC, milliseconds
        row = {
            "open_time": open_time, "open": 100.0, "high": 101.0, "low": 99.0,
            "close": 100.5, "volume": 2.0, "close_time": open_time + 59999,
            "quote_asset_volume": 200.0, "number_of_trades": 3,
            "taker_buy_base_asset_volume": 1.0, "taker_buy_quote_asset_volume": 100.0,
            "ignore": 0,
        }
        return pd.DataFrame([row], columns=COLUMNS)

    def test_valid_millisecond_kline_passes(self):
        frame, ts, missing, unit, expected_delta, close_delta = validate_kline_frame(
            self.valid_frame(), "spot", date(2024, 12, 31), "fixture.zip"
        )
        self.assertEqual(len(frame), 1)
        self.assertEqual(unit, 'ms')
        self.assertEqual(expected_delta, 59999)
        self.assertEqual(close_delta.iloc[0], expected_delta)
        self.assertEqual(ts.iloc[0], pd.Timestamp("2024-12-31T00:00:00Z"))
        self.assertEqual(len(missing), 1439)

    def test_close_time_must_match_interval_end(self):
        frame = self.valid_frame()
        frame.loc[0, "close_time"] = frame.loc[0, "open_time"]
        with self.assertRaisesRegex(ValueError, "close_time"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "bad-close.zip")

    def test_nonfinite_ohlc_is_rejected(self):
        frame = self.valid_frame()
        frame.loc[0, "open"] = float("inf")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "infinite-ohlc.zip")

    def test_nonfinite_volume_is_rejected(self):
        frame = self.valid_frame()
        frame.loc[0, "volume"] = float("inf")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "infinite-volume.zip")

    def test_taker_buy_base_cannot_exceed_total_base_volume(self):
        frame = self.valid_frame()
        frame.loc[0, "taker_buy_base_asset_volume"] = 2.1
        with self.assertRaisesRegex(ValueError, "Taker-buy base"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "taker-base-overflow.zip")

    def test_taker_buy_quote_cannot_exceed_total_quote_volume(self):
        frame = self.valid_frame()
        frame.loc[0, "taker_buy_quote_asset_volume"] = 200.1
        with self.assertRaisesRegex(ValueError, "Taker-buy quote"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "taker-quote-overflow.zip")

    def test_noninteger_timestamp_is_rejected(self):
        frame = self.valid_frame()
        frame["open_time"] = frame["open_time"].astype("float64")
        frame.loc[0, "open_time"] = frame.loc[0, "open_time"] + 0.5
        with self.assertRaisesRegex(ValueError, "Non-integer open_time"):
            validate_kline_frame(frame, "spot", date(2024, 12, 31), "fractional-time.zip")

    def test_coin_m_futures_uses_its_own_archive_prefix(self):
        path = source_path("cm_futures", "BTCUSD_PERP", date(2024, 12, 31))
        self.assertIn("data/futures/cm/", path)
        self.assertNotIn("data/futures/um/", path)

    def test_unknown_market_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported Binance market"):
            source_path("futures", "BTCUSDT", date(2024, 12, 31))

    def test_coin_m_parser_is_blocked_until_its_distinct_schema_is_implemented(self):
        with self.assertRaisesRegex(NotImplementedError, "COIN-M requires its own field schema"):
            validate_kline_frame(self.valid_frame(), "cm_futures", date(2024, 12, 31), "coinm.zip")


if __name__ == "__main__":
    unittest.main()
