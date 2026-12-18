import unittest
import pandas as pd

from scripts.build_xauusd_research_range import build_research_range, normalize_side_frame


def make_df(ts_list, close_list):
    idx = pd.to_datetime(ts_list, unit="ms", utc=True)
    return pd.DataFrame({"open": close_list, "high": close_list, "low": close_list, "close": close_list}, index=idx)


class TestNormalize(unittest.TestCase):
    def test_ms_timestamps(self):
        df = pd.DataFrame({"timestamp": [1000, 2000], "open": [1.0, 2.0], "high": [1.0, 2.0],
                           "low": [1.0, 2.0], "close": [1.0, 2.0]})
        out = normalize_side_frame(df, "x")
        self.assertEqual(len(out), 2)
        self.assertTrue(out.index.tz is not None)


class TestBuildResearchRange(unittest.TestCase):
    def test_single_source(self):
        bid = make_df([1000, 2000], [1.0, 2.0])
        ask = make_df([1000, 2000], [1.1, 2.1])
        res = build_research_range([{"name": "s1", "bid": bid, "ask": ask}])
        self.assertEqual(res["bid_unique_timestamps"], 2)
        self.assertEqual(res["common_timestamps"], 2)
        self.assertEqual(res["conflict_count"], 0)
        self.assertEqual(res["bid_duplicates_removed"], 0)

    def test_overlap_not_double_counted(self):
        # 21-month window inside 10-year range: shared timestamps counted once
        shared_ts = [1000, 2000, 3000]
        src_a = {"name": "ten_year", "bid": make_df(shared_ts + [4000], [1.0, 2.0, 3.0, 4.0]),
                 "ask": make_df(shared_ts + [4000], [1.1, 2.1, 3.1, 4.1])}
        src_b = {"name": "twenty_one_month", "bid": make_df(shared_ts, [1.0, 2.0, 3.0]),
                 "ask": make_df(shared_ts, [1.1, 2.1, 3.1])}
        res = build_research_range([src_a, src_b])
        # unique = 4, not 7
        self.assertEqual(res["bid_unique_timestamps"], 4)
        self.assertEqual(res["bid_duplicates_removed"], 3)
        self.assertEqual(res["conflict_count"], 0)

    def test_conflict_reported_not_resolved(self):
        # same timestamp, different close price -> conflict
        ts = [1000]
        src_a = {"name": "a", "bid": make_df(ts, [1.0]), "ask": make_df(ts, [1.1])}
        src_b = {"name": "b", "bid": make_df(ts, [9.9]), "ask": make_df(ts, [1.1])}
        res = build_research_range([src_a, src_b])
        self.assertGreaterEqual(res["conflict_count"], 1)
        # conflicted timestamp excluded from merged bid
        self.assertEqual(res["bid_unique_timestamps"], 0)

    def test_duplicate_timestamps_in_source_fail(self):
        idx = pd.to_datetime([1000, 1000], unit="ms", utc=True)
        df = pd.DataFrame({"open": [1.0, 2.0], "high": [1.0, 2.0], "low": [1.0, 2.0], "close": [1.0, 2.0]}, index=idx)
        with self.assertRaises(ValueError):
            build_research_range([{"name": "s", "bid": df, "ask": df}])

    def test_empty_sources_fail(self):
        with self.assertRaises(ValueError):
            build_research_range([])


if __name__ == "__main__":
    unittest.main()


import io as _io
import tempfile as _tempfile
from pathlib import Path as _Path
from scripts.backtest_xauusd_range import parse_csv_bytes
from scripts.build_xauusd_research_range import build_research_range, write_merged_outputs


class TestMergedOutputUsable(unittest.TestCase):
    def test_merged_csv_parses_and_dedups(self):
        ts = [1000, 2000, 3000]
        src_a = {"name": "a", "bid": make_df(ts + [4000], [1.0, 2.0, 3.0, 4.0]),
                 "ask": make_df(ts + [4000], [1.1, 2.1, 3.1, 4.1])}
        src_b = {"name": "b", "bid": make_df(ts, [1.0, 2.0, 3.0]),
                 "ask": make_df(ts, [1.1, 2.1, 3.1])}
        res = build_research_range([src_a, src_b])
        with _tempfile.TemporaryDirectory() as td:
            td = _Path(td)
            bid_p = td / "bid.csv"
            ask_p = td / "ask.csv"
            man_p = td / "manifest.json"
            write_merged_outputs(res, bid_p, ask_p, man_p)
            bid_bytes = bid_p.read_bytes()
            ask_bytes = ask_p.read_bytes()
            bid_df = parse_csv_bytes(bid_bytes, "bid")
            ask_df = parse_csv_bytes(ask_bytes, "ask")
            self.assertEqual(len(bid_df), 4)
            self.assertEqual(len(ask_df), 4)
            # no duplicate timestamps
            self.assertFalse(bid_df.index.has_duplicates)


if __name__ == "__main__":
    unittest.main()
