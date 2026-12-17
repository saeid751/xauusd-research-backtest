from datetime import date
import importlib.util
import json
import logging
import unittest
from unittest.mock import patch
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "download_xauusd.py"
SPEC = importlib.util.spec_from_file_location("download_xauusd", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class MonthRangeTests(unittest.TestCase):
    def test_partial_year_is_split_at_calendar_months(self):
        ranges = list(module.month_ranges(date(2025, 1, 15), date(2025, 4, 1)))
        self.assertEqual(
            ranges,
            [
                (date(2025, 1, 15), date(2025, 2, 1)),
                (date(2025, 2, 1), date(2025, 3, 1)),
                (date(2025, 3, 1), date(2025, 4, 1)),
            ],
        )

    def test_year_is_twelve_months(self):
        ranges = list(module.month_ranges(date(2025, 1, 1), date(2026, 1, 1)))
        self.assertEqual(len(ranges), 12)


class MonthlyFileRangeSelectionTests(unittest.TestCase):
    def test_overlapping_month_file_is_selected(self):
        path = Path("xauusd-m1-bid-2025-01-01-2025-02-01.csv")
        self.assertTrue(module._file_overlaps_range(
            path, date(2025, 1, 15), date(2025, 2, 1)))

    def test_non_overlapping_month_file_is_skipped(self):
        path = Path("xauusd-m1-bid-2024-12-01-2025-01-01.csv")
        self.assertFalse(module._file_overlaps_range(
            path, date(2025, 1, 1), date(2025, 2, 1)))


class DownloadClassificationTests(unittest.TestCase):
    def run_mock_download(self, stdout, stderr="", returncode=0):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(module, "RAW", Path(tmp)):
                completed = subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=returncode,
                    stdout=stdout, stderr=stderr
                )
                with patch.object(module, "_run_cli", return_value=completed):
                    return module.attempt_download(
                        "bid", date(2025, 1, 1), date(2025, 2, 1)
                    )

    def test_silent_success_without_csv_is_not_confirmed_no_data(self):
        status, _ = self.run_mock_download("")
        self.assertEqual(status, module.STATUS_FAILED)

    def test_explicit_empty_dataset_is_classified_as_no_data(self):
        status, _ = self.run_mock_download("Error: empty dataset")
        self.assertEqual(status, module.STATUS_NO_DATA)

    def test_partial_csv_from_nonzero_cli_exit_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            def failed_cli(side, a, b, workdir):
                workdir.mkdir(parents=True, exist_ok=True)
                lines = ["timestamp,open,high,low,close"]
                for i in range(12):
                    p = 2600 + i
                    lines.append(f"{1735689600000 + i * 60000},{p},{p + 1},{p - 1},{p + 0.5}")
                (workdir / "partial.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
                return subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=1, stdout="",
                    stderr="empty dataset after a failed request")
            with patch.object(module, "RAW", raw), patch.object(module, "_run_cli", side_effect=failed_cli):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1))
            self.assertEqual(status, module.STATUS_FAILED)
            self.assertIn("partial CSV", detail)
            self.assertFalse(module.expected_file("bid", date(2025, 1, 1), date(2025, 2, 1)).exists())


class ForceDownloadTests(unittest.TestCase):
    def test_existing_valid_file_is_reused_by_default(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "existing.csv"
            target.write_text("existing raw bytes", encoding="utf-8")
            with patch.object(module, "expected_file", return_value=target), \
                 patch.object(module, "is_valid_file", return_value=True), \
                 patch.object(module, "attempt_download") as attempt:
                status, detail = module.download_month("bid", date(2025, 1, 1), date(2025, 2, 1), 2, 0)
            self.assertEqual(status, module.STATUS_REUSED)
            self.assertIn(str(len("existing raw bytes")), detail)
            attempt.assert_not_called()

    def test_force_download_bypasses_valid_file_reuse(self):
        target = Path("existing.csv")
        with patch.object(module, "expected_file", return_value=target), \
             patch.object(module, "is_valid_file", return_value=True), \
             patch.object(module, "attempt_download", return_value=(module.STATUS_OK, "fresh")) as attempt:
            status, detail = module.download_month(
                "bid", date(2025, 1, 1), date(2025, 2, 1), 2, 0,
                force_download=True,
            )
        self.assertEqual(status, module.STATUS_OK)
        self.assertEqual(detail, "fresh")
        attempt.assert_called_once()

    def test_invalid_existing_raw_file_is_not_replaced_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "existing.csv"
            original = b"immutable original raw bytes"
            target.write_bytes(original)
            with patch.object(module, "expected_file", return_value=target), \
                 patch.object(module, "validate_csv_file", return_value=(False, "temporal gap")), \
                 patch.object(module, "attempt_download") as attempt:
                status, detail = module.download_month(
                    "bid", date(2025, 1, 1), date(2025, 2, 1), 2, 0,
                    force_download=False,
                )
            self.assertEqual(status, module.STATUS_FAILED)
            self.assertIn("left untouched", detail)
            self.assertEqual(target.read_bytes(), original)
            attempt.assert_not_called()


class ImportedManifestTests(unittest.TestCase):
    def test_no_data_month_is_preserved_in_no_download_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "data" / "raw" / "dukascopy"
            reports = root / "reports" / "data_quality"
            processed = root / "data" / "processed"
            logs = root / "logs"
            bid_dir = raw / "bid"
            bid_dir.mkdir(parents=True)
            reports.mkdir(parents=True)

            bid_file = bid_dir / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            rows = ["timestamp,open,high,low,close,volume"]
            expected = module.session_open_minute_series(
                pd.Timestamp("2025-01-01", tz="UTC"),
                pd.Timestamp("2025-02-01", tz="UTC"),
            ).index
            for i, timestamp in enumerate(expected):
                base_ms = timestamp.value // 1_000_000
                price = 2600 + i / 10_000
                rows.append(f"{base_ms},{price},{price + 0.2},{price - 0.2},{price + 0.1},1")
            bid_file.write_text("\n".join(rows) + "\n", encoding="utf-8")

            monthly_dir = root / "monthly" / "xauusd-raw-2025-01" / "reports" / "data_quality"
            monthly_dir.mkdir(parents=True)
            (monthly_dir / "xauusd_data_manifest.json").write_text(
                '{"month_attempts":[{"side":"ask","from":"2025-01-01","to":"2025-02-01",'
                '"status":"NO_DATA","detail":"provider returned no rows"}],'
                '"failed_months":[],"no_data_months":[{"side":"ask","from":"2025-01-01",'
                '"to":"2025-02-01"}]}',
                encoding="utf-8",
            )

            with patch.multiple(
                module, ROOT=root, RAW=raw, REPORTS=reports,
                PROCESSED=processed, LOGS=logs
            ):
                with patch("sys.argv", [
                    "download_xauusd.py", "--no-download",
                    "--start", "2025-01-01", "--end", "2025-02-01",
                    "--sides", "bid", "ask",
                    "--import-manifests", str(root / "monthly"), "--strict",
                ]):
                    exit_code = module.main()
                    logging.shutdown()

            self.assertEqual(exit_code, 2)
            final_manifest = json.loads(
                (reports / "xauusd_data_manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(final_manifest["status"], "COMPLETE_WITH_NO_DATA_WINDOWS")
            self.assertEqual(len(final_manifest["no_data_months"]), 1)
            self.assertEqual(final_manifest["no_data_months"][0]["side"], "ask")
            self.assertEqual(final_manifest["missing_monthly_files"], [])
            self.assertEqual(len(final_manifest["no_data_months"]), 1)


class TemporalValidationTests(unittest.TestCase):
    def make_month_file(self, root, missing_positions=()):
        start, end = date(2025, 1, 1), date(2025, 2, 1)
        expected = module.session_open_minute_series(
            pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
        ).index
        keep = expected.delete(list(missing_positions)) if missing_positions else expected
        frame = pd.DataFrame({
            "timestamp": keep.asi8 // 1_000_000,
            "open": 2600.0, "high": 2601.0, "low": 2599.0,
            "close": 2600.5, "volume": 1.0,
        })
        path = root / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
        frame.to_csv(path, index=False)
        return path, expected

    def test_complete_session_month_passes_temporal_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, _ = self.make_month_file(Path(tmp))
            valid, detail = module.validate_csv_file(path)
            self.assertTrue(valid, detail)
            self.assertIn("coverage=100.000000%", detail)

    def test_valid_nonempty_csv_with_eleven_minute_session_gap_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, _ = self.make_month_file(Path(tmp), range(100, 111))
            valid, detail = module.validate_csv_file(path)
            self.assertFalse(valid)
            self.assertIn("longest_missing_run=11m", detail)

    def test_valid_nonempty_csv_below_coverage_threshold_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, expected = self.make_month_file(Path(tmp), range(0, len(
                module.session_open_minute_series(
                    pd.Timestamp("2025-01-01", tz="UTC"),
                    pd.Timestamp("2025-02-01", tz="UTC")).index), 100))
            valid, detail = module.validate_csv_file(path)
            self.assertFalse(valid)
            self.assertIn("coverage=", detail)
            self.assertIn("minimum 99.500%", detail)

    def test_prelaunch_period_is_not_misrepresented_as_calendar_certified(self):
        report = module.session_coverage_report(
            pd.DatetimeIndex([pd.Timestamp("2010-01-04T10:00:00Z")]),
            date(2010, 1, 1), date(2010, 2, 1))
        self.assertEqual(report["status"], "UNVERIFIED_PRELAUNCH")

    def test_unclassified_nonflat_out_of_session_row_is_blocked(self):
        start, end = date(2025, 1, 1), date(2025, 2, 1)
        expected = module.session_open_minute_series(
            pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
        ).index
        extra = pd.Timestamp("2025-01-06T22:30:00Z")
        observed = expected.append(pd.DatetimeIndex([extra])).sort_values()
        frame = pd.DataFrame({
            "open": 2600.0, "high": 2601.0, "low": 2599.0,
            "close": 2600.5, "volume": 1.0,
        }, index=observed)
        with patch.object(module, "is_documented_closed_minute", return_value=False), \
             patch.object(module, "is_provider_break_boundary_minute", return_value=False), \
             patch.object(module, "is_us_holiday_close_boundary", return_value=False):
            report = module.session_coverage_report(observed, start, end, frame=frame)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["unclassified_out_of_session_rows"], 1)

    def test_documented_maintenance_break_print_is_classified_not_blocked(self):
        start, end = date(2025, 1, 1), date(2025, 2, 1)
        expected = module.session_open_minute_series(
            pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
        ).index
        extra = pd.Timestamp("2025-01-06T22:30:00Z")
        observed = expected.append(pd.DatetimeIndex([extra])).sort_values()
        frame = pd.DataFrame({
            "open": 2600.0, "high": 2601.0, "low": 2599.0,
            "close": 2600.5, "volume": 1.0,
        }, index=observed)
        report = module.session_coverage_report(observed, start, end, frame=frame)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["unclassified_out_of_session_rows"], 0)

    def test_zero_volume_flat_out_of_session_candle_is_preserved(self):
        start, end = date(2025, 1, 1), date(2025, 2, 1)
        expected = module.session_open_minute_series(
            pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
        ).index
        extra = pd.Timestamp("2025-01-04T12:00:00Z")
        observed = expected.append(pd.DatetimeIndex([extra])).sort_values()
        frame = pd.DataFrame({
            "open": 2600.0, "high": 2600.0, "low": 2600.0,
            "close": 2600.0, "volume": 0.0,
        }, index=observed)
        report = module.session_coverage_report(observed, start, end, frame=frame)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["unclassified_out_of_session_rows"], 0)


class BidAskOverlapTests(unittest.TestCase):
    def make_pair(self, ask_missing=0, negative_spread=False):
        index = pd.date_range("2025-01-06T00:00:00Z", periods=10_000, freq="min")
        bid = pd.DataFrame({"close": 2600.0}, index=index)
        ask_index = index[:-ask_missing] if ask_missing else index
        ask_close = 2599.0 if negative_spread else 2601.0
        ask = pd.DataFrame({"close": ask_close}, index=ask_index)
        return bid, ask

    def test_exactly_9999_percent_bid_ask_overlap_passes(self):
        bid, ask = self.make_pair(ask_missing=1)
        result = module.bid_ask_overlap_report(bid, ask)
        self.assertEqual(result["status"], "PASS")
        self.assertAlmostEqual(result["ask_overlap"], 0.9999)

    def test_bid_ask_overlap_below_9999_percent_is_blocked(self):
        bid, ask = self.make_pair(ask_missing=2)
        result = module.bid_ask_overlap_report(bid, ask)
        self.assertEqual(result["status"], "BLOCKED")

    def test_negative_ask_bid_spread_is_blocked(self):
        bid, ask = self.make_pair(negative_spread=True)
        result = module.bid_ask_overlap_report(bid, ask)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["negative_spread_rows"], 10_000)


class RetryOnEmptyTests(unittest.TestCase):
    def test_cli_explicitly_enables_empty_response_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(module.subprocess, "run") as run:
                module._run_cli("bid", date(2025, 1, 1), date(2025, 2, 1), Path(tmp))
            command = run.call_args.args[0]
            self.assertIn("--retry-on-empty", command)


class GapReportTests(unittest.TestCase):
    def report(self, start, end):
        index = pd.DatetimeIndex([pd.Timestamp(start), pd.Timestamp(end)])
        return module.gap_report(index)

    def test_weekend_closure_is_not_unexpected(self):
        result = self.report("2025-01-03T22:00:00Z", "2025-01-05T23:00:00Z")
        self.assertEqual(result["unexpected_runs"], 0)

    def test_multi_year_archive_hole_is_unexpected(self):
        result = self.report("2003-10-31T21:00:00Z", "2025-01-01T00:00:00Z")
        self.assertEqual(result["unexpected_runs"], 1)
        self.assertGreater(result["unexpected_minutes"], 72 * 60)

    def test_midweek_long_gap_is_not_hidden_as_market_closure(self):
        result = self.report("2025-01-06T10:00:00Z", "2025-01-07T10:00:00Z")
        self.assertEqual(result["unexpected_runs"], 1)


if __name__ == "__main__":
    unittest.main()
