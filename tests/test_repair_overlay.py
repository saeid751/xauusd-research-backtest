import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.build_xauusd_timeframes_flat import (
    apply_repair_overlay,
    expected_session_calendar,
    load_repair_overlay,
)


class RepairOverlayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / "repair.csv"
        self.ts = pd.Timestamp("2019-03-10T23:00:00Z")

    def tearDown(self):
        self.temp.cleanup()

    def write_overlay(self, timestamp=None):
        timestamp = timestamp or self.ts
        pd.DataFrame([
            {"timestamp": int(timestamp.value // 1_000_000), "side": "BID",
             "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.5,
             "volume": 0.1, "tick_count": 10},
            {"timestamp": int(timestamp.value // 1_000_000), "side": "ASK",
             "open": 100.2, "high": 101.2, "low": 99.2, "close": 100.7,
             "volume": 0.2, "tick_count": 10},
        ]).to_csv(self.path, index=False)

    def raw_frame(self, include_repair_minute=False):
        stamps = pd.to_datetime([
            "2019-03-10T22:59:00Z",
            *([self.ts.isoformat()] if include_repair_minute else []),
            "2019-03-11T00:00:00Z",
        ], utc=True)
        return pd.DataFrame({
            "open": [99.0] * len(stamps),
            "high": [100.0] * len(stamps),
            "low": [98.0] * len(stamps),
            "close": [99.5] * len(stamps),
            "volume": [0.05] * len(stamps),
        }, index=pd.DatetimeIndex(stamps, name="timestamp"))

    def test_load_and_apply_adds_only_missing_rows_without_mutating_raw(self):
        self.write_overlay()
        overlays = load_repair_overlay(self.path)
        raw = self.raw_frame()
        original_index = raw.index.copy()
        repaired, applied = apply_repair_overlay(
            raw, overlays, "BID", pd.Timestamp("2019-03-01T00:00:00Z")
        )
        self.assertEqual(applied, 1)
        self.assertEqual(len(repaired), 3)
        self.assertEqual(len(raw), 2)
        self.assertTrue(raw.index.equals(original_index))
        self.assertEqual(repaired.loc[self.ts, "open"], 100.0)
        self.assertEqual(repaired.loc[self.ts, "volume"], 0.1)
        self.assertTrue(repaired.index.is_monotonic_increasing)
        self.assertFalse(repaired.index.has_duplicates)

    def test_overlay_cannot_overwrite_existing_raw_timestamp(self):
        self.write_overlay()
        overlays = load_repair_overlay(self.path)
        with self.assertRaisesRegex(ValueError, "overwrite"):
            apply_repair_overlay(
                self.raw_frame(include_repair_minute=True), overlays, "BID",
                pd.Timestamp("2019-03-01T00:00:00Z")
            )

    def test_overlay_rejects_non_session_minute(self):
        closed = pd.Timestamp("2019-03-10T20:00:00Z")
        self.write_overlay(closed)
        overlays = load_repair_overlay(self.path)
        with self.assertRaisesRegex(ValueError, "non-session"):
            apply_repair_overlay(
                self.raw_frame(), overlays, "BID",
                pd.Timestamp("2019-03-01T00:00:00Z")
            )

    def test_overlay_requires_exact_bid_ask_timestamp_parity(self):
        self.write_overlay()
        frame = pd.read_csv(self.path)
        frame.loc[frame["side"] == "ASK", "timestamp"] += 60_000
        frame.to_csv(self.path, index=False)
        with self.assertRaisesRegex(ValueError, "do not match exactly"):
            load_repair_overlay(self.path)

    def test_expected_calendar_contains_the_repaired_minute(self):
        expected = expected_session_calendar(
            pd.Timestamp("2019-03-01T00:00:00Z"),
            pd.Timestamp("2019-04-01T00:00:00Z"),
        )
        self.assertTrue(bool(expected.loc[self.ts]))


if __name__ == "__main__":
    unittest.main()
