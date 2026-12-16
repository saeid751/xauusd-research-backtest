import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import pandas as pd

from scripts.build_xauusd_timeframes_flat import (
    aggregate_month, build, load_complete_bars, read_month,
)
from market_sessions import session_open_minute_series


class FlatArchiveTimeframeBuildTests(unittest.TestCase):

    def test_source_inventory_reports_unrecognized_csv_files(self):
        from scripts.build_xauusd_timeframes_flat import source_inventory

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "XAUUSD_2025-03_M1_BID.csv").write_text("timestamp,open,high,low,close,volume\\n")
            (root / "XAUUSD_2025-03_M1_ASK.csv").write_text("timestamp,open,high,low,close,volume\\n")
            (root / "backup.csv").write_text("not,the,archive,format\\n")
            (root / "notes.txt").write_text("ignored non-data file")
            found, expected, extras, invalid = source_inventory(
                root, [pd.Timestamp("2025-03-01T00:00:00Z")]
            )
            self.assertEqual(len(found), 2)
            self.assertEqual(expected, {"2025-03"})
            self.assertEqual(extras, [])
            self.assertEqual(invalid, ["backup.csv"])

    def test_duplicate_source_files_outside_requested_window_do_not_abort_build(self):
        from scripts.build_xauusd_timeframes_flat import source_inventory

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            extra_a, extra_b = root / "a", root / "b"
            extra_a.mkdir()
            extra_b.mkdir()
            in_range = root / "XAUUSD_2025-03_M1_BID.csv"
            duplicate_a = extra_a / "XAUUSD_2025-04_M1_BID.csv"
            duplicate_b = extra_b / "XAUUSD_2025-04_M1_BID.csv"
            for path in (in_range, duplicate_a, duplicate_b):
                path.write_text("timestamp,open,high,low,close,volume\\n")
            with patch.object(Path, "iterdir", return_value=iter([in_range, duplicate_a, duplicate_b])):
                found, expected, extras, invalid = source_inventory(
                    root, [pd.Timestamp("2025-03-01T00:00:00Z")]
                )
            self.assertEqual(set(found), {("2025-03", "BID")})
            self.assertEqual(expected, {"2025-03"})
            self.assertEqual(extras, ["2025-04"])
            self.assertEqual(invalid, [])

    def test_duplicate_source_files_inside_requested_window_remain_blocking(self):
        from scripts.build_xauusd_timeframes_flat import source_inventory

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "XAUUSD_2025-03_M1_BID.csv"
            source.write_text("timestamp,open,high,low,close,volume\\n")
            with patch.object(Path, "iterdir", return_value=iter([source, source])):
                with self.assertRaisesRegex(ValueError, "duplicate source file"):
                    source_inventory(root, [pd.Timestamp("2025-03-01T00:00:00Z")])

    def test_monthly_build_stitches_weekly_boundary_and_marks_missing_bins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for month, ts in (
                ("2025-03", pd.Timestamp("2025-03-31T20:00:00Z")),
                ("2025-04", pd.Timestamp("2025-04-01T20:00:00Z")),
            ):
                for side, shift in (("BID", 0.0), ("ASK", 0.2)):
                    pd.DataFrame([{
                        "timestamp": int(ts.timestamp() * 1000),
                        "open": 3000.0 + shift, "high": 3001.0 + shift,
                        "low": 2999.0 + shift, "close": 3000.5 + shift,
                        "volume": 1.0,
                    }]).to_csv(root / f"XAUUSD_{month}_M1_{side}.csv", index=False)

            result = build(root, "2025-03", "2025-05")
            self.assertEqual(result["status"], "BLOCKED_UNCLASSIFIED_SOURCE_GAPS",
                             {"missing": result["missing_source_files"], "errors": result["errors"], "months": result["months"]})
            self.assertGreater(result["total_incomplete_bars"], 0)
            self.assertGreaterEqual(result["total_complete_bars"], 0)
            self.assertAlmostEqual(
                result["complete_bar_ratio"],
                result["total_complete_bars"] / result["total_output_bars"],
            )
            self.assertEqual(result["source_file_count"], 4)
            self.assertEqual(result["output_file_count"], 30)

            for side in ("BID", "ASK"):
                weekly_path = root / f"XAUUSD_2025-03_W1_{side}.parquet"
                weekly = pd.read_parquet(weekly_path)
                boundary = weekly.loc[pd.Timestamp("2025-03-31T00:00:00Z")]
                self.assertEqual(int(boundary["source_m1_count"]), 2)
                self.assertGreater(int(boundary["expected_m1_count"]), 2)
                self.assertFalse(bool(boundary["is_complete"]))

                m5 = pd.read_parquet(root / f"XAUUSD_2025-03_M5_{side}.parquet")
                missing_bin = m5.loc[pd.Timestamp("2025-03-31T20:05:00Z")]
                self.assertEqual(int(missing_bin["source_m1_count"]), 0)
                self.assertFalse(bool(missing_bin["is_complete"]))
                self.assertTrue(pd.isna(missing_bin["open"]))
                complete = load_complete_bars(root / f"XAUUSD_2025-03_M5_{side}.parquet")
                self.assertNotIn(pd.Timestamp("2025-03-31T20:05:00Z"), complete.index)
                self.assertTrue(complete["is_complete"].all())

                mn1 = pd.read_parquet(root / f"XAUUSD_2025-03_MN1_{side}.parquet")
                self.assertEqual(len(mn1), 1)
                self.assertFalse(bool(mn1["is_complete"].iloc[0]))

    def test_read_month_preserves_zero_volume_nonflat_candle_with_valid_ohlc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ts = pd.Timestamp("2025-03-03T10:00:00Z")
            path = root / "XAUUSD_2025-03_M1_BID.csv"
            pd.DataFrame([{
                "timestamp": int(ts.timestamp() * 1000),
                "open": 3000.0, "high": 3001.0, "low": 2999.0,
                "close": 3000.5, "volume": 0.0,
            }]).to_csv(path, index=False)
            frame = read_month(path, pd.Timestamp("2025-03-01T00:00:00Z"), strict=True)
            self.assertEqual(float(frame.iloc[0]["volume"]), 0.0)
            self.assertEqual(float(frame.iloc[0]["open"]), 3000.0)
            self.assertEqual(float(frame.iloc[0]["high"]), 3001.0)
            self.assertEqual(float(frame.iloc[0]["low"]), 2999.0)
            self.assertEqual(float(frame.iloc[0]["close"]), 3000.5)

    def test_first_archive_month_is_clipped_to_first_available_m1_timestamp(self):
        from scripts.build_xauusd_timeframes_flat import expected_session_calendar

        start = pd.Timestamp("2003-05-01T00:00:00Z")
        end = pd.Timestamp("2003-06-01T00:00:00Z")
        expected = expected_session_calendar(start, end)
        archive_start = pd.Timestamp("2003-05-05T00:01:00Z")
        self.assertEqual(expected.index.min(), archive_start)
        self.assertTrue((expected.index >= archive_start).all())

    def test_expected_open_gap_audit_lists_missing_minutes_without_filling(self):
        from scripts.build_xauusd_timeframes_flat import audit_expected_open_m1_gaps

        start = pd.Timestamp("2025-03-03T10:00:00Z")
        expected_index = pd.date_range(start, periods=8, freq="min")
        expected = pd.Series(1, index=expected_index, dtype="int8")
        observed = expected_index.delete([2, 3, 6])
        result = audit_expected_open_m1_gaps(expected, observed)
        self.assertEqual(result["expected_open_m1_minutes"], 8)
        self.assertEqual(result["observed_expected_open_m1_minutes"], 5)
        self.assertEqual(result["missing_expected_open_m1_minutes"], 3)
        self.assertEqual([x["missing_minutes"] for x in result["missing_expected_open_runs"]], [2, 1])
        self.assertEqual(result["missing_expected_open_runs"][0]["start_utc"], "2025-03-03T10:02:00+00:00")
        self.assertEqual(result["missing_expected_open_runs"][0]["end_exclusive_utc"], "2025-03-03T10:04:00+00:00")
        self.assertTrue(all(x["classification"] == "UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR" for x in result["missing_expected_open_runs"]))
        self.assertIn("no candle is synthesized", result["policy"])

    def test_expected_open_gap_audit_rejects_unsorted_or_duplicate_source_index(self):
        from scripts.build_xauusd_timeframes_flat import audit_expected_open_m1_gaps

        start = pd.Timestamp("2025-03-03T10:00:00Z")
        expected = pd.Series(1, index=pd.date_range(start, periods=3, freq="min"), dtype="int8")
        with self.assertRaisesRegex(ValueError, "sorted and unique"):
            audit_expected_open_m1_gaps(expected, expected.index[[1, 0, 2]])
        with self.assertRaisesRegex(ValueError, "sorted and unique"):
            audit_expected_open_m1_gaps(expected, expected.index.append(expected.index[-1:]))

    def test_gap_audit_marks_missing_minute_as_unclassified(self):
        from scripts.build_xauusd_timeframes_flat import audit_expected_open_m1_gaps

        start = pd.Timestamp("2025-03-03T10:00:00Z")
        expected = pd.Series(1, index=pd.date_range(start, periods=5, freq="min"), dtype="int8")
        observed = expected.index.delete([1])
        audit = audit_expected_open_m1_gaps(expected, observed)
        self.assertEqual(audit["missing_expected_open_m1_minutes"], 1)
        self.assertEqual(audit["missing_expected_open_runs"][0]["classification"], "UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR")

    def test_complete_loader_rejects_string_false_completeness_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "string_false_flag.parquet"
            pd.DataFrame({
                "open": [3000.0], "high": [3001.0], "low": [2999.0], "close": [3000.5],
                "is_complete": ["False"], "session_model_status": ["KNOWN_LIVE_PRODUCT"],
                "source_m1_count": [1], "expected_m1_count": [1],
            }).to_parquet(path)
            with self.assertRaisesRegex(ValueError, "is_complete must contain non-null boolean"):
                load_complete_bars(path)

    def test_complete_loader_rejects_null_completeness_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "null_flag.parquet"
            pd.DataFrame({
                "open": [3000.0], "high": [3001.0], "low": [2999.0], "close": [3000.5],
                "is_complete": pd.Series([None], dtype="object"),
                "session_model_status": ["KNOWN_LIVE_PRODUCT"],
                "source_m1_count": [1], "expected_m1_count": [1],
            }).to_parquet(path)
            with self.assertRaisesRegex(ValueError, "is_complete must contain non-null boolean"):
                load_complete_bars(path)

    def test_complete_loader_rejects_files_without_completeness_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing_metadata.parquet"
            pd.DataFrame({"open": [1.0], "high": [1.0], "low": [1.0], "close": [1.0]}).to_parquet(path)
            with self.assertRaisesRegex(ValueError, "missing completeness fields"):
                load_complete_bars(path)

    def test_missing_month_side_blocks_manifest_and_keeps_expected_week_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ts = pd.Timestamp("2025-03-31T20:00:00Z")
            for side in ("BID",):
                pd.DataFrame([{
                    "timestamp": int(ts.timestamp() * 1000),
                    "open": 3000.0, "high": 3001.0, "low": 2999.0,
                    "close": 3000.5, "volume": 1.0,
                }]).to_csv(root / f"XAUUSD_2025-03_M1_{side}.csv", index=False)
            result = build(root, "2025-03", "2025-04")
            self.assertEqual(result["status"], "BLOCKED_INCOMPLETE_SOURCE_OR_BUILD")
            self.assertIn("XAUUSD_2025-03_M1_ASK.csv", result["missing_source_files"])

    def test_out_of_session_audit_separates_documented_closure_and_boundary_rows(self):
        from scripts.build_xauusd_timeframes_flat import classify_out_of_session_rows

        index = pd.DatetimeIndex([
            "2015-11-27T18:45:00Z",  # documented provider boundary print
            "2025-03-07T22:30:00Z",  # Friday daily maintenance closure
        ])
        expected = pd.Series(0, index=index, dtype="int8")
        audit = classify_out_of_session_rows(index, expected)
        self.assertEqual(audit["out_of_session_rows"], 2)
        self.assertEqual(audit["documented_closure_rows"], 1)
        self.assertEqual(audit["documented_boundary_rows"], 1)
        self.assertEqual(audit["unclassified_out_of_session_rows"], 0)

    def test_unexplained_postlaunch_out_of_session_print_is_counted_as_blocker(self):
        from scripts.build_xauusd_timeframes_flat import classify_out_of_session_rows

        index = pd.DatetimeIndex(["2025-03-07T22:30:00Z"])
        expected = pd.Series(0, index=index, dtype="int8")
        with patch("scripts.build_xauusd_timeframes_flat.is_provider_break_boundary_minute", return_value=False), \
             patch("scripts.build_xauusd_timeframes_flat.is_documented_boundary_print_minute", return_value=False), \
             patch("scripts.build_xauusd_timeframes_flat.is_documented_closed_minute", return_value=False):
            audit = classify_out_of_session_rows(index, expected)
        self.assertEqual(audit["unclassified_out_of_session_rows"], 1)

    def test_prelaunch_out_of_session_rows_remain_explicitly_unverified(self):
        from scripts.build_xauusd_timeframes_flat import classify_out_of_session_rows

        index = pd.DatetimeIndex(["2003-05-05T00:01:00Z"])
        expected = pd.Series(0, index=index, dtype="int8")
        audit = classify_out_of_session_rows(index, expected)
        self.assertEqual(audit["prelaunch_session_unverified_rows"], 1)
        self.assertEqual(audit["unclassified_out_of_session_rows"], 0)

    def test_2015_boundary_print_is_counted_but_excluded_from_derived_bars(self):
        index = pd.DatetimeIndex([
            "2015-11-27T18:44:00Z",
            "2015-11-27T18:45:00Z",
        ])
        frame = pd.DataFrame({
            "open": [100.0, 100.1], "high": [100.2, 100.3],
            "low": [99.9, 100.0], "close": [100.1, 100.2],
            "volume": [1.0, 0.0015],
        }, index=index)
        bars, _weekly, source_rows, out_of_session, boundary_prints = aggregate_month(
            frame, pd.Timestamp("2015-11-01", tz="UTC")
        )
        self.assertEqual(source_rows, 2)
        self.assertEqual(out_of_session, 1)
        self.assertEqual(boundary_prints, 1)
        row = bars["M5"].loc[pd.Timestamp("2015-11-27T18:40:00Z")]
        self.assertEqual(int(row["source_m1_count"]), 1)
        self.assertEqual(int(row["expected_m1_count"]), 5)
        self.assertFalse(bool(row["is_complete"]))

    def test_prelaunch_mtf_bars_are_never_marked_complete(self):
        month_start = pd.Timestamp("2003-05-01T00:00:00Z")
        index = pd.date_range("2003-05-05T00:01:00Z", periods=4, freq="min")
        close = pd.Series([2000.0, 2000.1, 2000.2, 2000.3], index=index)
        frame = pd.DataFrame({
            "open": close, "high": close + 0.1, "low": close - 0.1,
            "close": close, "volume": 1.0,
        }, index=index)
        bars, _weekly_expected, _rows, _out_of_session, _boundary = aggregate_month(frame, month_start)
        first_m5 = bars["M5"].loc[pd.Timestamp("2003-05-05T00:00:00Z")]
        self.assertEqual(first_m5["session_model_status"], "UNVERIFIED_PRE_LAUNCH")
        self.assertFalse(bool(first_m5["is_complete"]))

    def test_complete_calendar_month_produces_complete_mn1(self):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        expected = session_open_minute_series(start, end)
        index = expected.index[expected.eq(1)]
        close = 3000.0 + pd.RangeIndex(len(index)).to_numpy(dtype="float64") * 0.0001
        frame = pd.DataFrame({
            "open": close, "high": close + 0.1, "low": close - 0.1,
            "close": close, "volume": 1.0,
        }, index=index)
        bars, _weekly, source_rows, _out, _boundary_prints = aggregate_month(frame, start)
        monthly = bars["MN1"]
        self.assertEqual(len(monthly), 1)
        self.assertTrue(bool(monthly["is_complete"].iloc[0]))
        self.assertEqual(int(monthly["source_m1_count"].iloc[0]), source_rows)
        self.assertEqual(
            int(monthly["source_m1_count"].iloc[0]),
            int(monthly["expected_m1_count"].iloc[0]),
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "complete_mn1.parquet"
            monthly.to_parquet(path)
            loaded = load_complete_bars(path)
            self.assertEqual(len(loaded), 1)
            self.assertTrue(loaded["is_complete"].all())

    def test_non_minute_aligned_m1_timestamp_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "XAUUSD_2025-03_M1_BID.csv"
            ts = pd.Timestamp("2025-03-31T20:00:30Z")
            pd.DataFrame([{
                "timestamp": int(ts.timestamp() * 1000),
                "open": 3000.0, "high": 3001.0, "low": 2999.0,
                "close": 3000.5, "volume": 1.0,
            }]).to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "minute-aligned"):
                read_month(path, pd.Timestamp("2025-03-01T00:00:00Z"))


if __name__ == "__main__":
    unittest.main()
