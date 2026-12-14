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
    def setUp(self):
        # A previous test may have left a FileHandler pointing at a deleted temp directory.
        logging.basicConfig(
            level=logging.CRITICAL,
            handlers=[logging.NullHandler()],
            force=True,
        )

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
            rejected = list((raw / ".quarantine" / "bid").glob("*.rejected"))
            metadata = list((raw / ".quarantine" / "bid").glob("*.meta.json"))
            self.assertEqual(len(rejected), 1)
            self.assertEqual(len(metadata), 1)
            record = json.loads(metadata[0].read_text(encoding="utf-8"))
            self.assertEqual(record["sha256"], module.sha256_file(rejected[0]))
            self.assertEqual(list((raw / ".tmp").glob("bid-2025-01-01-*")), [])


class CliTimeoutTests(unittest.TestCase):
    def setUp(self):
        logging.basicConfig(
            level=logging.CRITICAL,
            handlers=[logging.NullHandler()],
            force=True,
        )

    def test_cli_uses_bounded_timeout(self):
        completed = subprocess.CompletedProcess(
            args=["dukascopy-node"], returncode=0, stdout="ok", stderr=""
        )
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            module.subprocess, "run", return_value=completed
        ) as run:
            module._run_cli(
                "bid", date(2025, 1, 1), date(2025, 2, 1), Path(tmp)
            )
        self.assertEqual(run.call_args.kwargs["timeout"], module.CLI_TIMEOUT_SECONDS)
        self.assertEqual(module.CLI_TIMEOUT_SECONDS, 900)

    def test_timeout_quarantines_partial_csv_and_never_publishes_canonical_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)

            def timeout_with_partial_output(side, start, end, workdir):
                (workdir / "partial.csv").write_text(
                    "timestamp,open,high,low,close,volume\\n"
                    "1735689600000,2600,2601,2599,2600.5,1\\n",
                    encoding="utf-8",
                )
                raise subprocess.TimeoutExpired(
                    cmd=["npx", "dukascopy-node"], timeout=module.CLI_TIMEOUT_SECONDS,
                    output=b"partial stdout", stderr=b"provider stalled",
                )

            with patch.object(module, "RAW", raw), patch.object(
                module, "_run_cli", side_effect=timeout_with_partial_output
            ):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1)
                )

            self.assertEqual(status, module.STATUS_FAILED)
            self.assertIn("timed out", detail)
            self.assertFalse(
                module.expected_file("bid", date(2025, 1, 1), date(2025, 2, 1)).exists()
            )
            rejected = list((raw / ".quarantine" / "bid").glob("*.rejected"))
            metadata = list((raw / ".quarantine" / "bid").glob("*.meta.json"))
            self.assertEqual(len(rejected), 1)
            self.assertEqual(len(metadata), 1)
            record = json.loads(metadata[0].read_text(encoding="utf-8"))
            self.assertEqual(record["exit_code"], 124)
            self.assertEqual(record["stdout_tail"], "partial stdout")
            self.assertEqual(record["stderr_tail"], "provider stalled")
            self.assertEqual(record["sha256"], module.sha256_file(rejected[0]))


class ForceDownloadTests(unittest.TestCase):
    def setUp(self):
        # Keep file logging isolated from TemporaryDirectory cleanup between tests.
        logging.basicConfig(
            level=logging.CRITICAL,
            handlers=[logging.NullHandler()],
            force=True,
        )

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

    def test_force_download_preserves_valid_existing_file_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "existing.csv"
            target.write_bytes(b"immutable valid raw bytes")
            before = (target.read_bytes(), module.sha256_file(target), target.stat().st_mtime_ns)
            with patch.object(module, "expected_file", return_value=target), \
                 patch.object(module, "is_valid_file", return_value=True), \
                 patch.object(module, "attempt_download") as attempt:
                status, detail = module.download_month(
                    "bid", date(2025, 1, 1), date(2025, 2, 1), 2, 0,
                    force_download=True,
                )
            self.assertEqual(status, module.STATUS_REUSED)
            self.assertIn("force_download_ignored=True", detail)
            self.assertEqual((target.read_bytes(), module.sha256_file(target),
                              target.stat().st_mtime_ns), before)
            attempt.assert_not_called()

    def test_force_download_does_not_replace_invalid_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "raw"
            target = raw / "bid" / "existing.csv"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"invalid existing bytes")
            before = (target.read_bytes(), module.sha256_file(target), target.stat().st_mtime_ns)
            with patch.object(module, "RAW", raw), \
                 patch.object(module, "expected_file", return_value=target), \
                 patch.object(module, "is_valid_file", return_value=False), \
                 patch.object(module, "attempt_download") as attempt:
                status, detail = module.download_month(
                    "bid", date(2025, 1, 1), date(2025, 2, 1), 2, 0,
                    force_download=True,
                )
            self.assertEqual(status, module.STATUS_CONFLICT)
            self.assertIn("NO_CLOBBER_CONFLICT", detail)
            self.assertEqual((target.read_bytes(), module.sha256_file(target),
                              target.stat().st_mtime_ns), before)
            self.assertFalse((raw / ".quarantine").exists())
            attempt.assert_not_called()

    def test_quarantine_directory_creation_failure_retains_staging(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            real_mkdir = Path.mkdir
            def fail_quarantine_mkdir(path, *args, **kwargs):
                if ".quarantine" in path.parts:
                    raise PermissionError("synthetic quarantine permission failure")
                return real_mkdir(path, *args, **kwargs)
            def cli_with_two_outputs(side, a, b, workdir):
                workdir.mkdir(parents=True, exist_ok=True)
                (workdir / "one.csv").write_text("candidate one", encoding="utf-8")
                (workdir / "two.csv").write_text("candidate two", encoding="utf-8")
                return subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=0, stdout="ok", stderr="")
            with patch.object(module, "RAW", raw), \
                 patch.object(module, "_run_cli", side_effect=cli_with_two_outputs), \
                 patch.object(module, "validate_new_download", return_value=(True, "valid")), \
                 patch.object(Path, "mkdir", new=fail_quarantine_mkdir):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1))
            staging_dirs = list((raw / ".tmp").glob("bid-2025-01-01-*"))
            self.assertEqual(status, module.STATUS_FAILED)
            self.assertIn("quarantine incomplete", detail)
            self.assertEqual(len(staging_dirs), 1)
            self.assertEqual(len(list(staging_dirs[0].glob("*.csv"))), 2)

    def test_retry_does_not_delete_staging_retained_by_prior_quarantine_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            real_mkdir = Path.mkdir
            def fail_quarantine_mkdir(path, *args, **kwargs):
                if ".quarantine" in path.parts:
                    raise PermissionError("synthetic quarantine permission failure")
                return real_mkdir(path, *args, **kwargs)
            def cli_with_two_outputs(side, a, b, workdir):
                workdir.mkdir(parents=True, exist_ok=True)
                (workdir / "one.csv").write_text("candidate one", encoding="utf-8")
                (workdir / "two.csv").write_text("candidate two", encoding="utf-8")
                return subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=0, stdout="ok", stderr="")
            args = ("bid", date(2025, 1, 1), date(2025, 2, 1))
            with patch.object(module, "RAW", raw), \
                 patch.object(module, "_run_cli", side_effect=cli_with_two_outputs), \
                 patch.object(module, "validate_new_download", return_value=(True, "valid")), \
                 patch.object(Path, "mkdir", new=fail_quarantine_mkdir):
                first_status, _ = module.attempt_download(*args)
            retained = list((raw / ".tmp").glob("bid-2025-01-01-*"))
            self.assertEqual(first_status, module.STATUS_FAILED)
            self.assertEqual(len(retained), 1)
            before = {p.name: p.read_bytes() for p in retained[0].glob("*.csv")}

            with patch.object(module, "RAW", raw), \
                 patch.object(module, "_run_cli", side_effect=cli_with_two_outputs), \
                 patch.object(module, "validate_new_download", return_value=(True, "valid")):
                second_status, detail = module.attempt_download(*args)
            self.assertEqual(second_status, module.STATUS_FAILED)
            self.assertIn("all outputs quarantined", detail)
            self.assertTrue(retained[0].exists())
            self.assertEqual(before, {p.name: p.read_bytes() for p in retained[0].glob("*.csv")})
            self.assertEqual(len(list((raw / ".tmp").glob("bid-2025-01-01-*"))), 1)

    def test_cli_error_without_csv_records_failure_without_claiming_no_data(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            completed = subprocess.CompletedProcess(
                args=["dukascopy-node"], returncode=1, stdout="",
                stderr="synthetic provider failure")
            with patch.object(module, "RAW", raw), \
                 patch.object(module, "_run_cli", return_value=completed):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1))
            self.assertEqual(status, module.STATUS_FAILED)
            self.assertNotEqual(status, module.STATUS_NO_DATA)
            records = list((raw / ".quarantine" / "bid").glob("cli_error_*.meta.json"))
            self.assertEqual(len(records), 1)
            metadata = json.loads(records[0].read_text(encoding="utf-8"))
            self.assertEqual(metadata["reason"], "synthetic provider failure")

    def test_multiple_valid_outputs_are_quarantined_before_staging_cleanup(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            def cli_with_two_outputs(side, a, b, workdir):
                workdir.mkdir(parents=True, exist_ok=True)
                (workdir / "one.csv").write_text("candidate one", encoding="utf-8")
                (workdir / "two.csv").write_text("candidate two", encoding="utf-8")
                return subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=0, stdout="ok", stderr="")
            with patch.object(module, "RAW", raw), \
                 patch.object(module, "_run_cli", side_effect=cli_with_two_outputs), \
                 patch.object(module, "validate_new_download", return_value=(True, "valid")):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1))
            self.assertEqual(status, module.STATUS_FAILED)
            self.assertIn("all outputs quarantined", detail)
            quarantined = list((raw / ".quarantine" / "bid").glob("*.rejected"))
            metadata = list((raw / ".quarantine" / "bid").glob("*.meta.json"))
            self.assertEqual(len(quarantined), 2)
            self.assertEqual(len(metadata), 2)
            self.assertEqual(list((raw / ".tmp").glob("bid-2025-01-01-*")), [])


    def test_publish_remains_successful_when_staging_unlink_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)
            candidate_bytes = b"timestamp,open,high,low,close,volume\\n"
            candidate_bytes += b"1735689600000,2600,2601,2599,2600,1\\n" * 12000

            def cli_one_valid_output(side, a, b, workdir):
                workdir.mkdir(parents=True, exist_ok=True)
                candidate = workdir / "candidate.csv"
                candidate.write_bytes(candidate_bytes)
                return subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=0, stdout="ok", stderr=""
                )

            real_unlink = Path.unlink
            def fail_candidate_unlink(path, *args, **kwargs):
                if path.name == "candidate.csv":
                    raise PermissionError("synthetic staging cleanup failure")
                return real_unlink(path, *args, **kwargs)

            target = raw / "bid" / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            with (
                patch.object(module, "RAW", raw),
                patch.object(module, "_run_cli", side_effect=cli_one_valid_output),
                patch.object(module, "validate_new_download", return_value=(True, "valid")),
                patch.object(Path, "unlink", new=fail_candidate_unlink),
            ):
                status, detail = module.attempt_download(
                    "bid", date(2025, 1, 1), date(2025, 2, 1)
                )

            self.assertEqual(status, module.STATUS_OK)
            self.assertTrue(target.is_file())
            self.assertIn("staging_cleanup_pending=True", detail)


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
            base_ms = 1735689600000
            for i in range(10_000):
                price = 2600 + i / 10
                rows.append(f"{base_ms + i * 60000},{price},{price + 0.2},{price - 0.2},{price + 0.1},1")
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
            ), patch.object(module, "setup_logging"):
                with patch("sys.argv", [
                    "download_xauusd.py", "--no-download",
                    "--start", "2025-01-01", "--end", "2025-02-01",
                    "--sides", "bid", "ask",
                    "--import-manifests", str(root / "monthly"), "--strict",
                ]):
                    exit_code = module.main()

            self.assertEqual(exit_code, 2)
            final_manifest = json.loads(
                (reports / "xauusd_data_manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(final_manifest["status"], "COMPLETE_WITH_NO_DATA_WINDOWS")
            self.assertEqual(len(final_manifest["no_data_months"]), 1)
            self.assertEqual(final_manifest["no_data_months"][0]["side"], "ask")
            self.assertEqual(final_manifest["missing_monthly_files"], [])
            self.assertEqual(len(final_manifest["no_data_months"]), 1)


class NewDownloadSessionCoverageTests(unittest.TestCase):
    def test_complete_expected_session_window_has_full_coverage(self):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        expected = module.session_open_minute_series(start, end)
        observed = expected.index[expected.eq(1)]
        result = module.audit_expected_session_coverage(observed, start, end)
        self.assertEqual(result["missing_expected_open_m1_minutes"], 0)
        self.assertEqual(result["coverage_ratio"], 1.0)
        self.assertEqual(result["longest_missing_run_minutes"], 0)

    def _write_valid_march_csv(self, path, drop_positions=()):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        expected = module.session_open_minute_series(start, end)
        index = expected.index[expected.eq(1)]
        if drop_positions:
            index = index.delete(list(drop_positions))
        price = 3000.0
        frame = pd.DataFrame({
            "timestamp": index.asi8 // 1_000_000,
            "open": price, "high": price + 0.1,
            "low": price - 0.1, "close": price, "volume": 1.0,
        })
        frame.to_csv(path, index=False)

    def test_validate_new_download_reports_but_does_not_assume_expected_open_gap_is_data_loss(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xauusd-m1-bid-2025-03-01-2025-04-01.csv"
            self._write_valid_march_csv(path, range(100, 111))
            valid, detail = module.validate_new_download(path)
            self.assertTrue(valid)
            self.assertIn("missing_expected_open_minutes=11", detail)
            self.assertIn("gap_gate=DEFERRED_TO_READ_ONLY_ARCHIVE_AUDIT", detail)

    def test_validate_new_download_accepts_zero_volume_nonflat_as_volume_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xauusd-m1-bid-2025-03-01-2025-04-01.csv"
            self._write_valid_march_csv(path)
            frame = pd.read_csv(path)
            frame.loc[100, "volume"] = 0.0
            frame.loc[100, "high"] += 0.1
            frame.to_csv(path, index=False)
            valid, detail = module.validate_csv_file(path)
            self.assertTrue(valid)
            self.assertIn("zero_volume_nonflat_rows=1", detail)
            self.assertIn("volume_semantics=UNRESOLVED", detail)

    def test_existing_structurally_valid_file_is_reused_without_new_download_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xauusd-m1-bid-2025-03-01-2025-04-01.csv"
            self._write_valid_march_csv(path, range(100, 111))
            self.assertTrue(module.is_valid_file(path))
            with patch.object(module, "expected_file", return_value=path), \
                 patch.object(module, "attempt_download") as attempt:
                status, _detail = module.download_month(
                    "bid", date(2025, 3, 1), date(2025, 4, 1), 1, 0)
            self.assertEqual(status, module.STATUS_REUSED)
            attempt.assert_not_called()

    def test_new_download_coverage_flags_long_expected_open_gap(self):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        expected = module.session_open_minute_series(start, end)
        observed = expected.index[expected.eq(1)]
        # Remove an 11-minute contiguous section without altering the expected calendar.
        result = module.audit_expected_session_coverage(observed.delete(range(100, 111)), start, end)
        self.assertEqual(result["missing_expected_open_m1_minutes"], 11)
        self.assertEqual(result["longest_missing_run_minutes"], 11)
        self.assertGreaterEqual(result["coverage_ratio"], module.MIN_NEW_DOWNLOAD_SESSION_COVERAGE)
        self.assertGreater(result["longest_missing_run_minutes"], module.MAX_NEW_DOWNLOAD_MISSING_RUN_MINUTES)

class RawCsvMinuteAlignmentTests(unittest.TestCase):
    def _write_csv(self, path: Path, second: int):
        timestamps = pd.date_range(
            "2025-01-01T00:00:00Z", periods=10000, freq="min"
        ) + pd.Timedelta(seconds=second)
        frame = pd.DataFrame({
            "timestamp": timestamps.asi8 // 1_000_000,
            "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5,
            "volume": 1.0,
        })
        frame.to_csv(path, index=False)

    def test_minute_aligned_m1_timestamps_are_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            self._write_csv(path, 0)
            valid, detail = module.validate_csv_file(path, min_rows=10000)
            self.assertTrue(valid, detail)

    def test_second_offset_m1_timestamps_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            self._write_csv(path, 30)
            valid, detail = module.validate_csv_file(path, min_rows=10000)
            self.assertFalse(valid)
            self.assertIn("minute-aligned", detail)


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
