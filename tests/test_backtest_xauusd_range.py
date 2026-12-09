import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.backtest_xauusd_range import (
    parse_csv_bytes, load_csv_paths, filter_range,
    expected_month_labels, validate_month_coverage,
)


def make_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["timestamp", "open", "high", "low", "close", "volume"])
    for r in rows:
        w.writerow(r)
    return buf.getvalue().encode()


class TestParseCsvBytes(unittest.TestCase):
    def test_basic_parse(self):
        data = make_csv([[1000, 1.0, 1.1, 0.9, 1.0, 1], [2000, 1.1, 1.2, 1.0, 1.1, 1]])
        df = parse_csv_bytes(data, "bid")
        self.assertEqual(len(df), 2)
        self.assertTrue(df.index.is_monotonic_increasing)

    def test_duplicate_timestamps_fail(self):
        data = make_csv([[1000, 1.0, 1.1, 0.9, 1.0, 1], [1000, 1.1, 1.2, 1.0, 1.1, 1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_missing_column_fails(self):
        data = b"timestamp,open,high,low,close\n1000,1,1,1,1\n"
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_non_numeric_fails(self):
        data = make_csv([[1000, "x", 1.1, 0.9, 1.0, 1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_unsorted_timestamps_fail(self):
        data = make_csv([[2000, 1.0, 1.1, 0.9, 1.0, 1], [1000, 1.1, 1.2, 1.0, 1.1, 1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_invalid_ohlc_geometry_fails(self):
        # high < close
        data = make_csv([[1000, 1.0, 1.0, 0.9, 1.2, 1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_non_positive_price_fails(self):
        data = make_csv([[1000, 0.0, 1.1, 0.9, 1.0, 1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")

    def test_negative_volume_fails(self):
        data = make_csv([[1000, 1.0, 1.1, 0.9, 1.0, -1]])
        with self.assertRaises(ValueError):
            parse_csv_bytes(data, "bid")


class TestFilterRange(unittest.TestCase):
    def test_filters_inclusive_exclusive(self):
        idx = pd.to_datetime([1000, 2000, 3000], unit="ms", utc=True)
        df = pd.DataFrame({"close": [1.0, 2.0, 3.0]}, index=idx)
        out = filter_range(df, pd.Timestamp(1500, unit="ms", tz="UTC"), pd.Timestamp(3000, unit="ms", tz="UTC"))
        # 2000 only (3000 excluded)
        self.assertEqual(len(out), 1)


class TestLoadCsvPaths(unittest.TestCase):
    def test_loads_and_checksums(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            p = td / "bid.csv"
            p.write_bytes(make_csv([[1000, 1.0, 1.1, 0.9, 1.0, 1]]))
            df, info = load_csv_paths([p], "bid")
            self.assertEqual(len(df), 1)
            self.assertEqual(len(info), 1)
            self.assertIn("sha256", info[0])


class TestCalendarMonthCoverage(unittest.TestCase):
    def _frame(self, months):
        index = pd.DatetimeIndex(
            [pd.Timestamp(f"{month}-01T00:00:00Z") for month in months]
        )
        return pd.DataFrame({"open": [1.0] * len(index)}, index=index)

    def test_exact_requested_months_pass(self):
        start = pd.Timestamp("2025-03-01", tz="UTC")
        end = pd.Timestamp("2025-06-01", tz="UTC")
        months = ["2025-03", "2025-04", "2025-05"]
        self.assertEqual(expected_month_labels(start, end), months)
        result = validate_month_coverage(
            self._frame(months), self._frame(months), start, end
        )
        self.assertTrue(result["all_months_present_on_both_sides"])
        self.assertEqual(result["expected_months"], 3)

    def test_missing_month_on_one_quote_side_fails(self):
        start = pd.Timestamp("2025-03-01", tz="UTC")
        end = pd.Timestamp("2025-06-01", tz="UTC")
        bid = self._frame(["2025-03", "2025-04", "2025-05"])
        ask = self._frame(["2025-03", "2025-05"])
        with self.assertRaisesRegex(ValueError, "missing_ask=\\['2025-04'\\]"):
            validate_month_coverage(bid, ask, start, end)

    def test_21_month_request_rejects_only_12_month_subset(self):
        start = pd.Timestamp("2025-03-01", tz="UTC")
        end = pd.Timestamp("2026-12-01", tz="UTC")
        available = pd.date_range("2025-12-01", "2026-11-01", freq="MS", tz="UTC")
        frame = pd.DataFrame({"open": [1.0] * len(available)}, index=available)
        with self.assertRaisesRegex(ValueError, "expected=21 months"):
            validate_month_coverage(frame, frame, start, end)


if __name__ == "__main__":
    unittest.main()


import hashlib
import io as _io
import json as _json
import tarfile as _tarfile
import tempfile as _tempfile
from pathlib import Path as _Path

from scripts import package_xauusd_month as _pkg
from scripts.backtest_xauusd_range import load_from_bundle_dir


class TestBundleValidationFailClosed(unittest.TestCase):
    def _make_bundle(self, root):
        raw = root / "raw"
        raw.mkdir(parents=True, exist_ok=True)
        # write minimal valid sides using package test helper style
        import csv as _csv
        import pandas as pd
        start = pd.Timestamp("2025-01-01T00:00:00Z")
        end = pd.Timestamp("2025-02-01T00:00:00Z")
        from market_sessions import session_open_minute_series
        expected = session_open_minute_series(start, end)
        timestamps = expected.index[expected.astype(bool)]
        for side in ("bid", "ask"):
            path = raw / side / "xauusd-m1-{}-2025-01-01-2025-02-01.csv".format(side)
            path.parent.mkdir(parents=True, exist_ok=True)
            off = 0.5 if side == "ask" else 0.0
            records = []
            for i, stamp in enumerate(timestamps):
                ts = int(stamp.timestamp() * 1000)
                close = 2600.0 + i / 1000 + off
                records.append([ts, close, close + 0.1, close - 0.1, close, 1])
            with path.open("w", newline="", encoding="utf-8") as s:
                w = _csv.writer(s)
                w.writerow(["timestamp", "open", "high", "low", "close", "volume"])
                w.writerows(records)
        bundle = root / "xauusd-2025-01.tar.gz"
        _pkg.write_bundle("2025-01", raw, bundle, 10_000)
        return bundle

    def test_valid_bundle_loads(self):
        with _tempfile.TemporaryDirectory() as td:
            td = _Path(td)
            bundle = self._make_bundle(td)
            bdir = td / "bundles"
            bdir.mkdir()
            import shutil
            shutil.copy(bundle, bdir / bundle.name)
            bid, ask, info = load_from_bundle_dir(bdir)
            self.assertGreater(len(bid), 0)
            self.assertGreater(len(ask), 0)

    def test_wrong_checksum_fails(self):
        with _tempfile.TemporaryDirectory() as td:
            td = _Path(td)
            bundle = self._make_bundle(td)
            # tamper: rewrite tar with modified csv bytes
            import tarfile as tf
            # Instead tamper manifest research_eligible by rebuilding? Use checksum mismatch via direct
            bdir = td / "bundles"
            bdir.mkdir()
            # tamper CSV payload while leaving manifest checksum unchanged
            import tarfile, io, json
            members = {}
            with tarfile.open(bundle, "r:gz") as tf:
                for m in tf.getmembers():
                    if m.isfile():
                        members[m.name] = tf.extractfile(m).read()
            # modify bid csv content
            bid_key = [k for k in members if k.startswith("bid/")][0]
            members[bid_key] = members[bid_key] + b"\n"
            out = bdir / "xauusd-2025-01.tar.gz"
            with tarfile.open(out, "w:gz") as tf:
                for name, data in members.items():
                    ti = tarfile.TarInfo(name)
                    ti.size = len(data)
                    tf.addfile(ti, io.BytesIO(data))
            with self.assertRaises(Exception):
                load_from_bundle_dir(bdir)

    def test_missing_manifest_fails(self):
        with _tempfile.TemporaryDirectory() as td:
            td = _Path(td)
            # create tar.gz without manifest
            import tarfile, io
            bdir = td / "bundles"
            bdir.mkdir()
            tar_path = bdir / "xauusd-2025-01.tar.gz"
            with tarfile.open(tar_path, "w:gz") as tf:
                info = tarfile.TarInfo("bid/x.csv")
                info.size = 4
                tf.addfile(info, io.BytesIO(b"1,2\n"))
            with self.assertRaises(Exception):
                load_from_bundle_dir(bdir)

    def test_not_verified_status_fails(self):
        with _tempfile.TemporaryDirectory() as td:
            td = _Path(td)
            bundle = self._make_bundle(td)
            # tamper manifest status to NOT VERIFIED by rebuilding tar
            import tarfile, io, json
            # read members
            members = {}
            with tarfile.open(bundle, "r:gz") as tf:
                for m in tf.getmembers():
                    if m.isfile():
                        members[m.name] = tf.extractfile(m).read()
            man = json.loads(members["manifest.json"])
            man["status"] = "NOT_VERIFIED"
            man["research_eligible"] = False
            members["manifest.json"] = json.dumps(man).encode()
            bdir = td / "bundles"
            bdir.mkdir()
            out = bdir / "xauusd-2025-01.tar.gz"
            with tarfile.open(out, "w:gz") as tf:
                for name, data in members.items():
                    ti = tarfile.TarInfo(name)
                    ti.size = len(data)
                    tf.addfile(ti, io.BytesIO(data))
            with self.assertRaises(Exception):
                load_from_bundle_dir(bdir)


if __name__ == "__main__":
    unittest.main()
