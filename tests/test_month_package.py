from __future__ import annotations

import csv
import hashlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from scripts import package_xauusd_month as package
from market_sessions import session_open_minute_series


class MonthlyBundleTests(unittest.TestCase):
    def write_side(self, root: Path, side: str, rows: int | None = None) -> Path:
        start = pd.Timestamp("2025-01-01T00:00:00Z")
        end = pd.Timestamp("2025-02-01T00:00:00Z")
        expected = session_open_minute_series(start, end)
        timestamps = expected.index[expected.astype(bool)]
        if rows is not None:
            timestamps = timestamps[:rows]
        path = root / side / f"xauusd-m1-{side}-2025-01-01-2025-02-01.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            for i, stamp in enumerate(timestamps):
                ts = int(stamp.timestamp() * 1000)
                close = 2600.0 + i / 1000 + (0.5 if side == "ask" else 0)
                writer.writerow([ts, close, close + 0.1, close - 0.1, close, 1])
        return path

    def test_short_sample_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid", rows=20)
            with self.assertRaisesRegex(ValueError, "minimum is"):
                package.inspect_csv(path, "2025-01", "bid")

    def test_bundle_round_trip_and_checksum(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            bid = self.write_side(raw, "bid")
            ask = self.write_side(raw, "ask")
            bundle = root / "out" / "xauusd-2025-01.tar.gz"
            manifest = package.write_bundle("2025-01", raw, bundle, 10_000)
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertEqual(manifest["bid_ask"]["negative_spread_rows"], 0)
            restore = root / "restored"
            restored = package.restore_bundle(bundle, "2025-01", restore, 10_000)
            for side, source in (("bid", bid), ("ask", ask)):
                name = source.name
                actual = restore / side / name
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                                 hashlib.sha256(actual.read_bytes()).hexdigest())
            self.assertEqual(restored["month"], "2025-01")

    def test_restore_refuses_to_overwrite_different_raw_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid")
            self.write_side(raw, "ask")
            bundle = root / "bundle.tar.gz"
            package.write_bundle("2025-01", raw, bundle, 10_000)
            restore = root / "restore"
            package.restore_bundle(bundle, "2025-01", restore, 10_000)
            target = restore / "bid" / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            target.write_text("different", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                package.restore_bundle(bundle, "2025-01", restore, 10_000)


if __name__ == "__main__":
    unittest.main()
