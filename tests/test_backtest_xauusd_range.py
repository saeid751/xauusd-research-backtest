import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.backtest_xauusd_range import (
    parse_csv_bytes, load_csv_paths, filter_range,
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


if __name__ == "__main__":
    unittest.main()
