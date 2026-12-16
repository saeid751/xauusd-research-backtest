import gzip
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import tsetmc_market_archive as module
from tsetmc_parallel_runner import select_pending_dates
import tsetmc_archive_integrity_audit as integrity_audit
import tsetmc_market_calendar as market_calendar
import tsetmc_build_backtest_ready as backtest_builder


def write_verified_raw(root: Path, day: date, rows=None):
    rows = [] if rows is None else rows
    raw = json.dumps({module.DAILY_MEMBER: rows}, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    compressed = gzip.compress(raw, compresslevel=6, mtime=0)
    path = root / str(day.year) / f"{day:%Y%m%d}.json.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(compressed)
    return {"date": day.strftime("%Y%m%d"), "status": "PASS" if rows else "NO_DATA",
            "raw_path": str(path), "raw_sha256": module.sha256(raw),
            "compressed_sha256": module.sha256(compressed)}


class ManifestTerminalGateTests(unittest.TestCase):
    def test_latest_manifest_entry_keeps_last_status_including_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.jsonl"
            lines = [{"date": "20260101", "status": "PASS"}, {"date": "20260101", "status": "FAIL"}]
            manifest.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
            latest = module.load_latest_manifest_entries(manifest)
            self.assertEqual(latest["20260101"]["status"], "FAIL")

    def test_all_candidate_dates_need_verified_pass_or_no_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day_pass, day_empty = date(2026, 1, 1), date(2026, 1, 2)
            pass_entry = write_verified_raw(root, day_pass, rows=[{"insCode": "1"}])
            empty_entry = write_verified_raw(root, day_empty)
            latest = {day_pass.strftime("%Y%m%d"): pass_entry, day_empty.strftime("%Y%m%d"): empty_entry}
            self.assertEqual(module.unresolved_candidate_dates([day_pass, day_empty], latest), [])

    def test_missing_or_failed_candidate_date_blocks_master_build(self):
        day1, day2 = date(2026, 1, 1), date(2026, 1, 2)
        latest = {day1.strftime("%Y%m%d"): {"date": "20260101", "status": "PASS"}}
        self.assertEqual(module.unresolved_candidate_dates([day1, day2], latest), ["20260101", "20260102"])
        latest[day1.strftime("%Y%m%d")]["status"] = "FAIL"
        self.assertEqual(module.unresolved_candidate_dates([day1], latest), ["20260101"])

    def test_corrupt_raw_artifact_blocks_candidate_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            day = date(2026, 1, 1)
            entry = write_verified_raw(Path(tmp), day)
            Path(entry["raw_path"]).write_bytes(b"corrupt")
            self.assertEqual(module.unresolved_candidate_dates([day], {entry["date"]: entry}), [entry["date"]])

    def test_instrument_master_refuses_to_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "raw"
            root.mkdir()
            output = Path(tmp) / "master.jsonl"
            output.write_text("existing-probe-master\n", encoding="utf-8")
            with self.assertRaises(module.ExtractionError):
                module.build_instrument_master(root, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "existing-probe-master\n")


class IntegrityAuditResumeTests(unittest.TestCase):
    def test_only_latest_passed_audits_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            records = [
                {"date": "20260101", "audit_status": "FAIL"},
                {"date": "20260102", "audit_status": "PASS"},
                {"date": "20260101", "audit_status": "PASS"},
                {"date": "20260102", "audit_status": "FAIL"},
            ]
            audit_path.write_text("".join(json.dumps(x) + "\n" for x in records), encoding="utf-8")
            self.assertEqual(integrity_audit.load_audited_dates(audit_path), {"20260101"})

    def test_audit_pass_is_not_reused_for_replaced_raw_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            audit_path.write_text(json.dumps({
                "date": "20260101", "audit_status": "PASS",
                "raw_path": "data/raw/original/2026/20260101.json.gz",
                "compressed_bytes": 100, "raw_bytes": 200,
            }) + "\n", encoding="utf-8")
            latest = {"20260101": {
                "date": "20260101", "status": "PASS",
                "raw_path": "data/raw/recovery/2026/20260101.json.gz",
                "compressed_bytes": 100, "raw_bytes": 200,
            }}
            self.assertEqual(integrity_audit.load_audited_dates(audit_path, latest), set())

    def test_audit_pass_is_reused_for_same_raw_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            identity = {
                "raw_path": "data/raw/2026/20260101.json.gz",
                "compressed_bytes": 100, "raw_bytes": 200,
            }
            audit_path.write_text(json.dumps({
                "date": "20260101", "audit_status": "PASS", **identity,
            }) + "\n", encoding="utf-8")
            latest = {"20260101": {"date": "20260101", "status": "PASS", **identity}}
            self.assertEqual(integrity_audit.load_audited_dates(audit_path, latest), {"20260101"})

    def test_audit_pass_with_stored_hashes_requires_hash_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            identity = {
                "raw_path": "data/raw/2026/20260101.json.gz",
                "compressed_bytes": 100, "raw_bytes": 200,
            }
            audit_path.write_text(json.dumps({
                "date": "20260101", "audit_status": "PASS", **identity,
                "compressed_sha256": "old-compressed", "raw_sha256": "old-raw",
            }) + "\n", encoding="utf-8")
            latest = {"20260101": {"date": "20260101", "status": "PASS", **identity,
                                   "compressed_sha256": "new-compressed", "raw_sha256": "new-raw"}}
            self.assertEqual(integrity_audit.load_audited_dates(audit_path, latest), set())

    def test_audit_one_accepts_verified_no_data_file_at_matching_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            day = "20260101"
            path = Path(tmp) / "2026" / f"{day}.json.gz"
            path.parent.mkdir(parents=True)
            raw = json.dumps({module.DAILY_MEMBER: []}, separators=(",", ":")).encode()
            compressed = gzip.compress(raw, compresslevel=6, mtime=0)
            path.write_bytes(compressed)
            item = {"date": day, "status": "NO_DATA", "raw_path": str(path),
                    "raw_bytes": len(raw), "compressed_bytes": len(compressed),
                    "raw_sha256": module.sha256(raw), "compressed_sha256": module.sha256(compressed),
                    "row_count": 0, "distinct_insCode": 0, "duplicate_insCode": 0,
                    "invalid_insCode": 0, "missing_required_fields": 0}
            result = integrity_audit.audit_one(item)
            self.assertEqual(result["audit_status"], "PASS")
            self.assertEqual(result["compressed_sha256"], module.sha256(compressed))
            self.assertEqual(result["raw_sha256"], module.sha256(raw))

    def test_audit_one_rejects_raw_path_for_wrong_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "2026" / "20260102.json.gz"
            path.parent.mkdir(parents=True)
            raw = json.dumps({module.DAILY_MEMBER: []}, separators=(",", ":")).encode()
            compressed = gzip.compress(raw, compresslevel=6, mtime=0)
            path.write_bytes(compressed)
            item = {"date": "20260101", "status": "NO_DATA", "raw_path": str(path),
                    "raw_bytes": len(raw), "compressed_bytes": len(compressed),
                    "raw_sha256": module.sha256(raw), "compressed_sha256": module.sha256(compressed),
                    "row_count": 0, "distinct_insCode": 0, "duplicate_insCode": 0,
                    "invalid_insCode": 0, "missing_required_fields": 0}
            result = integrity_audit.audit_one(item)
            self.assertEqual(result["audit_status"], "FAIL")
            self.assertIn("raw_path/date mismatch", result["error"])

    def test_failed_audit_remains_retryable(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            audit_path.write_text(json.dumps({"date": "20260101", "audit_status": "FAIL"}) + "\n", encoding="utf-8")
            self.assertEqual(integrity_audit.load_audited_dates(audit_path), set())


class FastResumeSelectionTests(unittest.TestCase):
    def test_terminal_checkpoints_are_skipped_without_hashing_raw_files(self):
        days = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)]
        latest = {
            "20260101": {"status": "PASS", "raw_path": "does/not/need/to/be/read"},
            "20260102": {"status": "NO_DATA", "raw_path": "also/not/read"},
            "20260103": {"status": "FAIL", "raw_path": "retry-me"},
        }
        self.assertEqual(select_pending_dates(days, latest), [days[2]])

    def test_terminal_status_without_raw_path_is_not_skipped(self):
        day = date(2026, 1, 1)
        self.assertEqual(select_pending_dates([day], {"20260101": {"status": "PASS"}}), [day])

    def test_missing_or_nonterminal_manifest_entry_is_pending(self):
        days = [date(2026, 1, 1), date(2026, 1, 2)]
        latest = {"20260101": {"status": "FAIL", "raw_path": "x"}}
        self.assertEqual(select_pending_dates(days, latest), days)


class BacktestBuilderGateTests(unittest.TestCase):
    def test_share_change_gate_accepts_current_report_schema(self):
        report = {
            "unique_events_in_source": 8,
            "unique_events_sampled": 3,
            "matched_within_1pct": 3,
            "unmatched": 0,
            "unverifiable": 0,
            "match_rate": 1.0,
        }
        self.assertTrue(backtest_builder.share_change_gate_passes(report))

    def test_share_change_gate_rejects_no_sampled_events(self):
        report = {
            "unique_events_sampled": 0,
            "matched_within_1pct": 0,
            "unmatched": 0,
            "match_rate": None,
        }
        self.assertFalse(backtest_builder.share_change_gate_passes(report))

    def test_share_change_gate_rejects_unmatched_events(self):
        report = {
            "unique_events_sampled": 3,
            "matched_within_1pct": 2,
            "unmatched": 1,
            "match_rate": 2/3,
        }
        self.assertFalse(backtest_builder.share_change_gate_passes(report))

    def test_share_change_gate_rejects_missing_match_rate(self):
        report = {
            "unique_events_sampled": 3,
            "matched_within_1pct": 3,
            "unmatched": 0,
            "match_rate": None,
        }
        self.assertFalse(backtest_builder.share_change_gate_passes(report))


class MarketCalendarClassificationTests(unittest.TestCase):
    def test_tse_ifb_weekly_closure_is_thursday_and_friday(self):
        self.assertTrue(market_calendar.is_weekly_market_closure(date(2026, 12, 17)))
        self.assertTrue(market_calendar.is_weekly_market_closure(date(2026, 12, 18)))
        self.assertFalse(market_calendar.is_weekly_market_closure(date(2026, 12, 16)))
        self.assertFalse(market_calendar.is_weekly_market_closure(date(2026, 12, 19)))

    @staticmethod
    def row(close, high, low):
        return {
            "xNivInuClMresIbs": close,
            "xNivInuPbMresIbs": high,
            "xNivInuPhMresIbs": low,
        }

    def test_unchanged_tse_and_ifb_rows_are_carry_forward(self):
        previous = {"TSE": self.row(100, 105, 95), "IFB": self.row(20, 22, 18)}
        current = {"TSE": self.row(100, 105, 95), "IFB": self.row(20, 22, 18)}
        classification, evidence = market_calendar.classify_index_date(current, previous)
        self.assertEqual(classification, "INDEX_CARRY_FORWARD")
        self.assertEqual(evidence["TSE"]["changed_fields"], [])
        self.assertEqual(evidence["IFB"]["changed_fields"], [])

    def test_movement_in_either_index_is_active(self):
        previous = {"TSE": self.row(100, 105, 95), "IFB": self.row(20, 22, 18)}
        current = {"TSE": self.row(100, 105, 95), "IFB": self.row(20, 23, 18)}
        classification, evidence = market_calendar.classify_index_date(current, previous)
        self.assertEqual(classification, "INDEX_MOVEMENT")
        self.assertEqual(evidence["IFB"]["changed_fields"], ["xNivInuPbMresIbs"])

    def test_first_index_record_is_unverified_not_carry_forward(self):
        current = {"TSE": self.row(100, 105, 95)}
        classification, evidence = market_calendar.classify_index_date(current, {"TSE": None})
        self.assertEqual(classification, "FIRST_INDEX_RECORD")
        self.assertEqual(evidence["TSE"]["status"], "FIRST_RECORD")

    def test_movement_takes_precedence_over_another_index_first_record(self):
        current = {"TSE": self.row(100, 105, 95), "IFB": self.row(20, 23, 18)}
        previous = {"TSE": None, "IFB": self.row(20, 22, 18)}
        classification, evidence = market_calendar.classify_index_date(current, previous)
        self.assertEqual(classification, "INDEX_MOVEMENT")
        self.assertEqual(evidence["TSE"]["status"], "FIRST_RECORD")


class RequestDeadlineTests(unittest.TestCase):
    def test_request_reads_incrementally_and_returns_payload(self):
        class FakeResponse:
            status = 200
            headers = {"Content-Type": "application/json"}
            def __init__(self): self.parts = [b'{"ok":', b'true}', b""]
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read1(self, size): return self.parts.pop(0)
        from unittest.mock import patch
        with patch.object(module.urllib.request, "urlopen", return_value=FakeResponse()):
            raw, status, ctype, attempts = module.request_bytes("https://example.invalid", retries=1)
        self.assertEqual(raw, b'{"ok":true}')
        self.assertEqual((status, ctype, attempts), (200, "application/json", 1))

    def test_request_deadline_is_checked_after_final_read(self):
        class FakeResponse:
            status = 200
            headers = {"Content-Type": "application/json"}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read1(self, size): return b""
        from unittest.mock import patch
        with patch.object(module.urllib.request, "urlopen", return_value=FakeResponse()), patch.object(module.time, "monotonic", side_effect=[0.0, 0.0, 61.0]):
            with self.assertRaises(module.ExtractionError):
                module.request_bytes("https://example.invalid", retries=1)

    def test_manifest_later_fail_overrides_prior_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.jsonl"
            records = [
                {"date": "20260101", "status": "PASS", "raw_path": "old.gz"},
                {"date": "20260101", "status": "FAIL", "detail": "timeout"},
            ]
            manifest.write_text("".join(json.dumps(x) + "\n" for x in records), encoding="utf-8")
            self.assertNotIn("20260101", module.load_manifest(manifest))


if __name__ == "__main__":
    unittest.main()
