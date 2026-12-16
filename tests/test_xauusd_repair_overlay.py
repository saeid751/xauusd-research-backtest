import unittest
from pathlib import Path

import pandas as pd

from scripts.build_xauusd_timeframes_flat import (
    apply_repair_overlay,
    load_repair_overlay,
)


ROOT = Path(__file__).resolve().parents[1]
OVERLAY_PATH = ROOT / "reports" / "repairs" / "xauusd_2019-03-10_23h_m1_bid_ask.csv"
START = pd.Timestamp("2019-03-10T23:00:00Z")


class XauusdRepairOverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.overlays = load_repair_overlay(OVERLAY_PATH)

    def test_overlay_has_60_contiguous_paired_rows_per_side(self):
        bid = self.overlays["BID"]
        ask = self.overlays["ASK"]
        expected = pd.date_range(START, periods=60, freq="min")
        self.assertEqual(len(bid), 60)
        self.assertEqual(len(ask), 60)
        self.assertTrue(bid.index.equals(expected))
        self.assertTrue(ask.index.equals(expected))
        for frame in (bid, ask):
            self.assertTrue(frame.index.is_unique)
            self.assertTrue(frame.index.is_monotonic_increasing)
            self.assertTrue((frame["high"] >= frame[["open", "close", "low"]].max(axis=1)).all())
            self.assertTrue((frame["low"] <= frame[["open", "close", "high"]].min(axis=1)).all())
            self.assertTrue((frame["volume"] >= 0).all())
        for column in ("open", "high", "low", "close"):
            self.assertTrue((ask[column] > bid[column]).all())

    def test_overlay_adds_only_missing_rows_and_preserves_raw_frame(self):
        raw_index = pd.DatetimeIndex(
            list(pd.date_range("2019-03-10T22:55:00Z", periods=5, freq="min"))
            + list(pd.date_range("2019-03-11T00:00:00Z", periods=5, freq="min")),
            name="timestamp",
        )
        raw = pd.DataFrame(
            {
                "open": 1296.0,
                "high": 1296.1,
                "low": 1295.9,
                "close": 1296.05,
                "volume": 0.0,
            },
            index=raw_index,
        )
        original = raw.copy(deep=True)
        for side in ("BID", "ASK"):
            combined, added = apply_repair_overlay(
                raw, self.overlays, side, pd.Timestamp("2019-03-01T00:00:00Z")
            )
            self.assertEqual(added, 60)
            self.assertEqual(len(combined), 70)
            self.assertTrue(combined.index.is_unique)
            self.assertTrue(combined.index.is_monotonic_increasing)
            self.assertTrue(combined.loc[START:START + pd.Timedelta(minutes=59)].index.equals(
                pd.date_range(START, periods=60, freq="min")
            ))
            pd.testing.assert_frame_equal(raw, original)

    def test_overlay_refuses_to_overwrite_an_existing_raw_timestamp(self):
        ts = START
        raw = pd.DataFrame(
            [{"open": 1296.0, "high": 1296.1, "low": 1295.9, "close": 1296.05, "volume": 0.0}],
            index=pd.DatetimeIndex([ts], name="timestamp"),
        )
        with self.assertRaisesRegex(ValueError, "would overwrite"):
            apply_repair_overlay(
                raw, self.overlays, "BID", pd.Timestamp("2019-03-01T00:00:00Z")
            )


if __name__ == "__main__":
    unittest.main()
