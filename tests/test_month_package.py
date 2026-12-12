from __future__ import annotations

import csv
import hashlib
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from scripts import package_xauusd_month as package
from market_sessions import session_open_minute_series


class MonthlyBundleTests(unittest.TestCase):
    def write_side(
        self,
        root: Path,
        side: str,
        rows: int | None = None,
        include_out_of_session_flat: bool = False,
    ) -> Path:
        start = pd.Timestamp("2025-01-01T00:00:00Z")
        end = pd.Timestamp("2025-02-01T00:00:00Z")
        expected = session_open_minute_series(start, end)
        timestamps = expected.index[expected.astype(bool)]
        if rows is not None:
            timestamps = timestamps[:rows]
        path = root / side / f"xauusd-m1-{side}-2025-01-01-2025-02-01.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        records = []
        side_offset = 0.5 if side == "ask" else 0.0
        for i, stamp in enumerate(timestamps):
            ts = int(stamp.timestamp() * 1000)
            close = 2600.0 + i / 1000 + side_offset
            records.append([ts, close, close + 0.1, close - 0.1, close, 1])
        if include_out_of_session_flat:
            stamp = pd.Timestamp("2025-01-04T12:00:00Z")
            ts = int(stamp.timestamp() * 1000)
            close = 2600.0 + side_offset
            records.append([ts, close, close, close, close, 0])
        records.sort(key=lambda row: row[0])
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            writer.writerows(records)
        return path

    def test_short_sample_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid", rows=20)
            with self.assertRaisesRegex(ValueError, "minimum is"):
                package.inspect_csv(path, "2025-01", "bid")

    def test_bundle_rejects_even_one_bid_ask_timestamp_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid")
            ask = self.write_side(raw, "ask")
            frame = pd.read_csv(ask)
            frame = frame.drop(index=100).reset_index(drop=True)
            frame.to_csv(ask, index=False)
            with self.assertRaisesRegex(ValueError, "timestamps must match exactly"):
                package.build_manifest("2025-01", raw, 10_000)

    def test_bundle_round_trip_and_checksum(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            bid = self.write_side(raw, "bid")
            ask = self.write_side(raw, "ask")
            bundle = root / "out" / "xauusd-2025-01.tar.gz"
            manifest = package.write_bundle("2025-01", raw, bundle, 10_000)
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertEqual(manifest["files"]["bid"]["out_of_session_documented_closure_rows"], 0)
            self.assertEqual(manifest["bid_ask"]["negative_spread_rows"], 0)
            restore = root / "restored"
            restored = package.restore_bundle(bundle, "2025-01", restore, 10_000)
            for side, source in (("bid", bid), ("ask", ask)):
                name = source.name
                actual = restore / side / name
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                                 hashlib.sha256(actual.read_bytes()).hexdigest())
            self.assertEqual(restored["month"], "2025-01")

    def test_zero_volume_flat_rows_outside_session_are_retained(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(
                root, "bid", include_out_of_session_flat=True
            )
            frame, detail = package.inspect_csv(path, "2025-01", "bid")
            self.assertEqual(len(frame), detail["rows"])
            self.assertEqual(detail["out_of_session_rows"], 1)
            self.assertEqual(detail["out_of_session_flat_zero_volume_rows"], 1)

    def test_zero_volume_nonflat_candle_inside_session_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid")
            frame = pd.read_csv(path)
            frame.loc[100, "volume"] = 0.0
            frame.loc[100, "high"] += 0.1
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "zero-volume candles are not flat"):
                package.inspect_csv(path, "2025-01", "bid")

    def test_nonflat_or_positive_volume_out_of_session_rows_are_rejected(self):
        for mutation in ("nonflat", "positive_volume"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                path = self.write_side(
                    root, "bid", include_out_of_session_flat=True
                )
                frame = pd.read_csv(path)
                outside_ts = int(pd.Timestamp("2025-01-04T12:00:00Z").timestamp() * 1000)
                row_mask = frame["timestamp"].eq(outside_ts)
                if mutation == "nonflat":
                    frame.loc[row_mask, "high"] += 0.1
                else:
                    frame.loc[row_mask, "volume"] = 1
                frame.to_csv(path, index=False)
                with patch.object(package, "is_documented_closed_minute", return_value=False), \
                     patch.object(package, "is_provider_break_boundary_minute", return_value=False), \
                     patch.object(package, "is_us_holiday_close_boundary", return_value=False):
                    expected_error = (
                        "zero-volume candles are not flat"
                        if mutation == "nonflat"
                        else "neither zero-volume flat candles"
                    )
                    with self.assertRaisesRegex(ValueError, expected_error):
                        package.inspect_csv(path, "2025-01", "bid")

    def test_nonflat_rows_inside_documented_holiday_closure_are_preserved_and_flagged(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid")
            frame = pd.read_csv(path)
            stamp = pd.Timestamp("2025-01-20T20:00:00Z")
            close = 2700.0
            extra = pd.DataFrame([{
                "timestamp": int(stamp.timestamp() * 1000),
                "open": close, "high": close + 0.2, "low": close - 0.1,
                "close": close + 0.1, "volume": 0.5,
            }])
            pd.concat([frame, extra], ignore_index=True).sort_values("timestamp").to_csv(path, index=False)
            inspected, detail = package.inspect_csv(path, "2025-01", "bid")
            self.assertEqual(len(inspected), len(frame) + 1)
            self.assertEqual(detail["out_of_session_documented_closure_rows"], 1)
            self.assertEqual(detail["out_of_session_rows"], 1)

    def test_exact_documented_close_boundary_print_is_recorded_not_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid", include_out_of_session_flat=True)
            frame = pd.read_csv(path)
            outside_ts = int(pd.Timestamp("2025-01-04T12:00:00Z").timestamp() * 1000)
            row_mask = frame["timestamp"].eq(outside_ts)
            frame.loc[row_mask, "high"] += 0.1
            frame.loc[row_mask, "volume"] = 1
            frame.to_csv(path, index=False)
            with patch.object(package, "is_us_holiday_close_boundary", return_value=True):
                _frame, detail = package.inspect_csv(path, "2025-01", "bid")
            self.assertEqual(detail["out_of_session_documented_boundary_rows"], 1)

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
