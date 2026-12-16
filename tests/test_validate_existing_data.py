import importlib.util
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "validate_existing_data.py"
SPEC = importlib.util.spec_from_file_location("validate_existing_data", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class ExactBidAskCertificationTests(unittest.TestCase):
    def base_report(self):
        side = {"rows": 100, "errors": [], "duplicates": 0, "invalid_ohlc_rows": 0,
                "gap_analysis": {"unexpected_over_threshold": 0}, "invalid_volume_rows": 0,
                "zero_volume_nonflat_rows": 0}
        return {
            "sides": {"bid": dict(side), "ask": dict(side)},
            "missing_months_by_side": {"bid": [], "ask": []},
            "bid_ask_alignment": {
                "timestamp_match_ratio": 1.0,
                "bid_only_timestamps": 0,
                "ask_only_timestamps": 0,
                "negative_spread_rows": 0,
            },
        }


    def test_audit_detects_negative_bid_ask_spread_in_non_close_ohlc_field(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for side in ("bid", "ask"):
                (root / side).mkdir()
            stamps = pd.date_range("2025-01-06T10:00:00Z", periods=2, freq="min")
            bid = pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [100.0, 100.0], "high": [100.2, 100.2],
                "low": [99.8, 99.8], "close": [100.1, 100.1],
                "volume": [1.0, 1.0],
            })
            ask = pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [99.9, 100.0], "high": [100.3, 100.3],
                "low": [99.7, 99.7], "close": [100.2, 100.2],
                "volume": [1.0, 1.0],
            })
            bid.to_csv(root / "bid" / "xauusd-m1-bid-2025-01-01-2025-02-01.csv", index=False)
            ask.to_csv(root / "ask" / "xauusd-m1-ask-2025-01-01-2025-02-01.csv", index=False)
            with patch.object(module, "RAW", root):
                report = module.audit(sides=("bid", "ask"))
            alignment = report["bid_ask_alignment"]
            self.assertEqual(alignment["negative_spread_rows"], 1)
            self.assertEqual(alignment["negative_spread_rows_by_field"]["open"], 1)
            self.assertEqual(alignment["negative_spread_rows_by_field"]["close"], 0)
            problems = module.certification_errors(report, ("bid", "ask"))
            self.assertTrue(any("negative Bid/Ask spread" in item for item in problems))

    def test_exact_timestamp_parity_has_no_blocker(self):
        report = self.base_report()
        self.assertEqual(module.certification_errors(report, ("bid", "ask")), [])

    def test_any_unclassified_session_gap_blocks_certification_even_below_review_threshold(self):
        report = self.base_report()
        report["sides"]["bid"]["gap_analysis"] = {
            "unexpected_runs": 1, "unexpected_over_threshold": 0,
            "unexpected_minutes": 1, "review_threshold_minutes": 10,
        }
        problems = module.certification_errors(report, ("bid", "ask"))
        self.assertTrue(any("unclassified in-session gaps remain" in item for item in problems))
    def test_one_unmatched_timestamp_blocks_certification(self):
        report = self.base_report()
        report["bid_ask_alignment"]["ask_only_timestamps"] = 1
        problems = module.certification_errors(report, ("bid", "ask"))
        self.assertTrue(any("do not match exactly" in item for item in problems))

    def test_one_bid_only_timestamp_blocks_certification(self):
        report = self.base_report()
        report["bid_ask_alignment"]["bid_only_timestamps"] = 1
        problems = module.certification_errors(report, ("bid", "ask"))
        self.assertTrue(any("do not match exactly" in item for item in problems))

    def test_zero_volume_nonflat_rows_are_warning_not_price_only_blocker(self):
        report = self.base_report()
        report["sides"]["ask"]["zero_volume_nonflat_rows"] = 1
        problems = module.certification_errors(report, ("bid", "ask"))
        self.assertEqual(problems, [])

    def test_volume_dependent_mode_blocks_zero_volume_nonflat_rows(self):
        report = self.base_report()
        report["sides"]["ask"]["zero_volume_nonflat_rows"] = 1
        problems = module.certification_errors(
            report, ("bid", "ask"), require_volume_integrity=True
        )
        self.assertTrue(any("volume-dependent mode" in item for item in problems))

    def test_invalid_volume_rows_block_certification(self):
        report = self.base_report()
        report["sides"]["bid"]["invalid_volume_rows"] = 1
        problems = module.certification_errors(report, ("bid", "ask"))
        self.assertTrue(any("invalid, non-finite or negative volume" in item for item in problems))

    def test_strict_price_only_cli_passes_with_volume_warning(self):
        report = self.base_report()
        report["sides"]["ask"]["zero_volume_nonflat_rows"] = 1
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "audit.json"
            with patch.object(module, "audit", return_value=report), \
                 patch.object(module, "OUT", output), \
                 patch.object(sys, "argv", ["validate_existing_data.py", "--strict"]):
                exit_code = module.main()
            saved = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(exit_code, 0)
        self.assertEqual(saved["research_mode"], "price_only")
        self.assertEqual(saved["certification"], "PASS_WITH_VOLUME_WARNINGS")
        self.assertEqual(saved["certification_blockers"], [])

    def test_volume_dependent_cli_blocks_with_volume_warning(self):
        report = self.base_report()
        report["sides"]["ask"]["zero_volume_nonflat_rows"] = 1
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "audit.json"
            with patch.object(module, "audit", return_value=report), \
                 patch.object(module, "OUT", output), \
                 patch.object(sys, "argv", ["validate_existing_data.py", "--volume-dependent"]):
                exit_code = module.main()
            saved = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(exit_code, 2)
        self.assertEqual(saved["research_mode"], "volume_dependent")
        self.assertEqual(saved["certification"], "BLOCKED")
        self.assertTrue(any("volume-dependent mode" in item for item in saved["certification_blockers"]))

    def test_load_side_rejects_non_finite_ohlc_values(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "bid"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            stamps = pd.date_range("2025-01-06T10:00:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, float("inf")],
                "high": [2600.0, float("inf")],
                "low": [2600.0, float("inf")],
                "close": [2600.0, float("inf")],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("bid")
            self.assertEqual(stats["files"][0]["status"], "INVALID_ROWS")
            self.assertEqual(stats["files"][0]["invalid_ohlc_rows"], 1)
            self.assertTrue(any("invalid_ohlc_rows" in item for item in stats["errors"]))

    def test_load_side_rejects_non_increasing_timestamps_within_a_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "bid"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            stamps = pd.to_datetime(
                ["2025-01-06T00:01:00Z", "2025-01-06T00:00:00Z"]
            )
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.0, 2600.0],
                "low": [2600.0, 2600.0], "close": [2600.0, 2600.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("bid")
            self.assertEqual(stats["files"][0]["status"], "INVALID_ROWS")
            self.assertEqual(stats["files"][0]["non_increasing_timestamp_sequence"], 1)
            self.assertTrue(any("non_increasing_timestamp_sequence" in item for item in stats["errors"]))

    def test_load_side_rejects_timestamps_outside_filename_window(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "ask"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-ask-2025-01-01-2025-02-01.csv"
            stamps = pd.to_datetime(
                ["2025-02-01T00:00:00Z", "2025-02-01T00:01:00Z"]
            )
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.0, 2600.0],
                "low": [2600.0, 2600.0], "close": [2600.0, 2600.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("ask")
            self.assertEqual(stats["files"][0]["status"], "INVALID_ROWS")
            self.assertEqual(stats["files"][0]["timestamps_outside_filename_window"], 1)
            self.assertTrue(any("timestamps_outside_filename_window" in item for item in stats["errors"]))


    def test_load_side_rejects_noncanonical_filename(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "bid"
            side_dir.mkdir()
            path = side_dir / "unexpected-name.csv"
            stamps = pd.date_range("2025-01-06T00:00:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.0, 2600.0],
                "low": [2600.0, 2600.0], "close": [2600.0, 2600.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("bid")
            self.assertEqual(stats["files"][0]["status"], "ERROR")
            self.assertIn("non-canonical BID M1 filename", stats["files"][0]["error"])
            self.assertEqual(len(stats["errors"]), 1)

    def test_load_side_rejects_reversed_filename_window(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "ask"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-ask-2025-02-01-2025-01-01.csv"
            stamps = pd.date_range("2025-01-06T00:00:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.0, 2600.0],
                "low": [2600.0, 2600.0], "close": [2600.0, 2600.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("ask")
            self.assertEqual(stats["files"][0]["status"], "ERROR")
            self.assertIn("filename window must satisfy from < to", stats["files"][0]["error"])
            self.assertEqual(len(stats["errors"]), 1)


    def test_load_side_rejects_non_monthly_partial_window(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "bid"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-bid-2025-01-15-2025-02-01.csv"
            stamps = pd.date_range("2025-01-15T00:00:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.0, 2600.0],
                "low": [2600.0, 2600.0], "close": [2600.0, 2600.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("bid")
            self.assertEqual(stats["files"][0]["status"], "ERROR")
            self.assertIn("non-canonical partial-month window", stats["files"][0]["error"])

    def test_load_side_allows_documented_archive_start_partial_month(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "ask"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-ask-2003-05-05-2003-06-01.csv"
            stamps = pd.date_range("2003-05-05T00:01:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [400.0, 400.0], "high": [400.0, 400.0],
                "low": [400.0, 400.0], "close": [400.0, 400.0],
                "volume": [1.0, 1.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                frame, stats = module.load_side("ask")
            self.assertEqual(stats["files"][0]["status"], "OK")
            self.assertEqual(len(frame), 2)

    def test_load_side_reports_zero_volume_nonflat_candles(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            side_dir = root / "bid"
            side_dir.mkdir()
            path = side_dir / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            stamps = pd.date_range("2025-01-06T00:00:00Z", periods=2, freq="min")
            pd.DataFrame({
                "timestamp": stamps.asi8 // 1_000_000,
                "open": [2600.0, 2600.0], "high": [2600.1, 2600.0],
                "low": [2599.9, 2600.0], "close": [2600.0, 2600.0],
                "volume": [0.0, 0.0],
            }).to_csv(path, index=False)
            with patch.object(module, "RAW", root):
                _frame, stats = module.load_side("bid")
            self.assertEqual(stats["zero_volume_rows"], 2)
            self.assertEqual(stats["zero_volume_flat_rows"], 1)
            self.assertEqual(stats["zero_volume_nonflat_rows"], 1)
            self.assertEqual(stats["invalid_volume_rows"], 0)
            self.assertEqual(stats["errors"], [])
            self.assertEqual(stats["volume_semantics_status"], "WARNING_ZERO_VOLUME_NONFLAT")
            self.assertEqual(stats["volume_semantics_warnings"], [
                {"file": path.name, "zero_volume_nonflat_rows": 1}
            ])
            self.assertEqual(stats["files"][0]["status"], "OK_WITH_VOLUME_WARNINGS")


if __name__ == "__main__":
    unittest.main()
