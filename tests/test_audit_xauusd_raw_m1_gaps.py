from __future__ import annotations

import tempfile
import unittest
import hashlib
import json
from unittest.mock import patch
from pathlib import Path

import pandas as pd

from scripts.audit_xauusd_raw_m1_gaps import audit
from scripts.build_xauusd_timeframes_flat import expected_session_calendar, read_month
from market_sessions import session_open_minute_series
from scripts.diagnose_xauusd_zero_volume_nonflat import inspect as inspect_zero_volume, _timestamp_parity, assess_root_cause


class RawM1GapAuditTests(unittest.TestCase):
    def _write_month(self, root: Path, drop_bid=(), drop_ask=()):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        index = session_open_minute_series(start, end).index
        index = index[session_open_minute_series(start, end).eq(1)]
        for side, dropped in (("BID", drop_bid), ("ASK", drop_ask)):
            side_index = index.delete(list(dropped)) if dropped else index
            close = pd.Series(3000.0, index=side_index)
            frame = pd.DataFrame({
                "timestamp": side_index.asi8 // 1_000_000,
                "open": close.to_numpy(),
                "high": close.to_numpy() + 0.1,
                "low": close.to_numpy() - 0.1,
                "close": close.to_numpy(),
                "volume": 1.0,
            })
            frame.to_csv(root / f"XAUUSD_2025-03_M1_{side}.csv", index=False)

    def test_first_archive_month_does_not_count_pre_source_dates_as_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            start = pd.Timestamp("2003-05-01T00:00:00Z")
            end = pd.Timestamp("2003-06-01T00:00:00Z")
            expected = expected_session_calendar(start, end)
            index = expected.index[expected.eq(1)]
            for side in ("BID", "ASK"):
                price = 2000.0
                frame = pd.DataFrame({
                    "timestamp": index.asi8 // 1_000_000,
                    "open": price, "high": price + 0.1,
                    "low": price - 0.1, "close": price, "volume": 1.0,
                })
                frame.to_csv(root / f"XAUUSD_2003-05_M1_{side}.csv", index=False)
            result = audit(root, "2003-05", "2003-06")
            self.assertEqual(result["totals_by_side"], {"BID": 0, "ASK": 0})
            self.assertEqual(result["archive_source_audit_status"], "PASS")
            self.assertEqual(result["price_only_research_status"], "BLOCKED_UNVERIFIED_PRE_LAUNCH_SESSION_REGIME")
            self.assertEqual(result["archive_m1_start_utc"], "2003-05-05T00:01:00+00:00")

    def test_complete_month_bid_ask_audit_passes_without_modifying_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            before = {p.name: p.read_bytes() for p in root.glob("*.csv")}
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["archive_source_audit_status"], "PASS")
            self.assertEqual(result["totals_by_side"], {"BID": 0, "ASK": 0})
            self.assertEqual(result["bid_ask_unmatched_timestamps"], 0)
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.glob("*.csv")})

    def test_zero_volume_flat_candles_are_counted_in_full_archive_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            for side in ("BID", "ASK"):
                path = root / f"XAUUSD_2025-03_M1_{side}.csv"
                frame = pd.read_csv(path)
                price = float(frame.loc[100, "close"])
                frame.loc[100, ["open", "high", "low", "close"]] = price
                frame.loc[100, "volume"] = 0.0
                frame.to_csv(path, index=False)
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["zero_volume_rows_by_side"], {"BID": 1, "ASK": 1})
            self.assertEqual(result["zero_volume_flat_rows_by_side"], {"BID": 1, "ASK": 1})

    def test_zero_volume_nonflat_candle_is_volume_warning_not_price_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            path = root / "XAUUSD_2025-03_M1_BID.csv"
            frame = pd.read_csv(path)
            frame.loc[100, "volume"] = 0.0
            frame.to_csv(path, index=False)
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["archive_source_audit_status"], "PASS")
            self.assertEqual(result["price_only_research_status"], "PASS")
            self.assertEqual(result["volume_dependent_research_status"], "BLOCKED")
            self.assertEqual(result["volume_semantics_status"], "UNRESOLVED")
            self.assertEqual(result["zero_volume_nonflat_rows_by_side"]["BID"], 1)
            self.assertEqual(len(result["volume_semantics_warnings"]), 1)
            self.assertEqual(result["candle_quality_failures"], [])

    def test_strict_month_reader_accepts_zero_volume_nonflat_with_valid_ohlc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            path = root / "XAUUSD_2025-03_M1_BID.csv"
            raw = pd.read_csv(path)
            raw.loc[100, "volume"] = 0.0
            raw.to_csv(path, index=False)
            frame = read_month(path, pd.Timestamp("2025-03-01T00:00:00Z"), strict=True)
            self.assertEqual(float(frame.iloc[100]["volume"]), 0.0)
            self.assertGreater(float(frame.iloc[100]["high"]), float(frame.iloc[100]["low"]))

    def test_common_missing_expected_minute_is_reported_for_both_sides(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root, drop_bid=(100,), drop_ask=(100,))
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["archive_source_audit_status"], "BLOCKED")
            self.assertEqual(result["totals_by_side"], {"BID": 1, "ASK": 1})
            self.assertEqual(result["bid_ask_unmatched_timestamps"], 0)
            bid = result["months"][0]["sides"]["BID"]["gap_audit"]
            self.assertEqual(bid["missing_expected_open_m1_minutes"], 1)
            self.assertEqual(bid["missing_expected_open_runs"][0]["classification"],
                             "UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR")

    def test_optional_manifest_verification_checks_hash_size_rows_and_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            bundle = {"month": "2025-03"}
            for side in ("BID", "ASK"):
                path = root / f"XAUUSD_2025-03_M1_{side}.csv"
                frame = pd.read_csv(path)
                timestamps = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
                key = side.lower()
                bundle[f"{key}_file"] = path.name
                bundle[f"{key}_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                bundle[f"{key}_size"] = path.stat().st_size
                bundle[f"{key}_rows"] = len(frame)
                bundle[f"{key}_first"] = timestamps.min().isoformat()
                bundle[f"{key}_last"] = timestamps.max().isoformat()
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps({"total_months": 1, "bundles": [bundle]}), encoding="utf-8")
            result = audit(root, "2025-03", "2025-04", manifest_path)
            self.assertEqual(result["manifest_verification"]["enabled"], True)
            self.assertEqual(result["file_integrity_failures"], [])
            self.assertEqual(result["months"][0]["sides"]["BID"]["manifest_verification"]["verified"], True)
            bundle["bid_sha256"] = "0" * 64
            manifest_path.write_text(json.dumps({"total_months": 1, "bundles": [bundle]}), encoding="utf-8")
            blocked = audit(root, "2025-03", "2025-04", manifest_path)
            self.assertEqual(blocked["archive_source_audit_status"], "BLOCKED")
            self.assertEqual(len(blocked["file_integrity_failures"]), 1)

    def test_read_error_is_recorded_and_audit_continues_without_stale_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root)
            real_read_month = __import__(
                "scripts.audit_xauusd_raw_m1_gaps", fromlist=["read_month"]
            ).read_month
            calls = {"count": 0}
            def fail_first(path, *args, **kwargs):
                calls["count"] += 1
                if calls["count"] == 1:
                    raise ValueError("synthetic malformed CSV")
                return real_read_month(path, *args, **kwargs)
            with patch("scripts.audit_xauusd_raw_m1_gaps.read_month", side_effect=fail_first):
                result = audit(root, "2025-03", "2025-04")
            self.assertEqual(len(result["read_failures"]), 1)
            failed = result["months"][0]["sides"]["BID"]
            self.assertEqual(failed["status"], "ERROR_READING_FILE")
            self.assertEqual(failed["manifest_verification"]["verified"], None)
            self.assertEqual(failed["manifest_verification"]["reason"],
                             "not_checked_due_to_read_error")
            self.assertEqual(result["months"][0]["sides"]["ASK"]["status"],
                             "PASS_STRUCTURE_WITH_GAP_AUDIT")

    def test_read_error_in_second_month_does_not_reuse_prior_manifest_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundles = []
            for month in ("2025-03", "2025-04"):
                start = pd.Timestamp(f"{month}-01T00:00:00Z")
                end = start + pd.offsets.MonthBegin(1)
                calendar = expected_session_calendar(start, end)
                index = calendar.index[calendar.eq(1)]
                bundle = {"month": month}
                for side in ("BID", "ASK"):
                    price = 3000.0
                    frame = pd.DataFrame({
                        "timestamp": index.asi8 // 1_000_000,
                        "open": price, "high": price + 0.1,
                        "low": price - 0.1, "close": price, "volume": 1.0,
                    })
                    path = root / f"XAUUSD_{month}_M1_{side}.csv"
                    frame.to_csv(path, index=False)
                    key = side.lower()
                    bundle[f"{key}_file"] = path.name
                    bundle[f"{key}_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                    bundle[f"{key}_size"] = path.stat().st_size
                    bundle[f"{key}_rows"] = len(frame)
                    timestamps = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
                    bundle[f"{key}_first"] = timestamps.min().isoformat()
                    bundle[f"{key}_last"] = timestamps.max().isoformat()
                bundles.append(bundle)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({
                "total_months": len(bundles), "bundles": bundles
            }), encoding="utf-8")

            real_read_month = __import__(
                "scripts.audit_xauusd_raw_m1_gaps", fromlist=["read_month"]
            ).read_month
            calls = {"count": 0}
            def fail_on_second_month_bid(path, *args, **kwargs):
                calls["count"] += 1
                if Path(path).name == "XAUUSD_2025-04_M1_BID.csv":
                    raise ValueError("synthetic second-month read failure")
                return real_read_month(path, *args, **kwargs)

            with patch("scripts.audit_xauusd_raw_m1_gaps.read_month",
                       side_effect=fail_on_second_month_bid):
                result = audit(root, "2025-03", "2025-05", manifest)

            march_bid = result["months"][0]["sides"]["BID"]["manifest_verification"]
            april_bid = result["months"][1]["sides"]["BID"]["manifest_verification"]
            april_ask = result["months"][1]["sides"]["ASK"]["manifest_verification"]
            self.assertTrue(march_bid["verified"])
            self.assertEqual(april_bid["verified"], None)
            self.assertEqual(april_bid["reason"], "not_checked_due_to_read_error")
            self.assertTrue(april_ask["verified"])
            self.assertEqual(len(result["read_failures"]), 1)

    def test_side_only_missing_minute_is_reported_as_bid_ask_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root, drop_ask=(100,))
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["archive_source_audit_status"], "BLOCKED")
            self.assertEqual(result["totals_by_side"], {"BID": 0, "ASK": 1})
            self.assertEqual(result["bid_ask_unmatched_timestamps"], 1)


class ZeroVolumeDiagnosticEvidenceTests(unittest.TestCase):
    def _write(self, path: Path, drop=()):
        stamps = pd.date_range("2015-07-20T09:10:00Z", periods=15, freq="min")
        stamps = stamps.delete(list(drop)) if drop else stamps
        rows = []
        for i, stamp in enumerate(stamps):
            price = 3300.0 + i
            rows.append({"timestamp": stamp.value // 1_000_000,
                         "open": price, "high": price + 0.1,
                         "low": price - 0.1, "close": price, "volume": 1.0})
        rows[5]["volume"] = 0.0
        rows[5]["high"] += 0.5
        pd.DataFrame(rows).to_csv(path, index=False)

    def test_diagnostic_reports_hash_size_and_five_minute_context_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "BID.csv"
            self._write(path)
            before = path.read_bytes()
            result = inspect_zero_volume(path, "2015-07")
            self.assertEqual(result["bytes"], len(before))
            self.assertEqual(result["sha256"], hashlib.sha256(before).hexdigest())
            self.assertEqual(result["zero_volume_nonflat_rows"], 1)
            self.assertTrue(result["zero_volume_nonflat_records"][0]
                            ["context_minus_plus_5_minutes"])
            self.assertEqual(result["certification"], "NOT_CERTIFIED_DIAGNOSTIC_ONLY")
            self.assertEqual(path.read_bytes(), before)

    def test_diagnostic_reports_bid_ask_timestamp_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            bid = Path(tmp) / "BID.csv"
            ask = Path(tmp) / "ASK.csv"
            self._write(bid)
            self._write(ask, drop=(3,))
            parity = _timestamp_parity(
                inspect_zero_volume(bid, "2015-07"),
                inspect_zero_volume(ask, "2015-07"))
            self.assertFalse(parity["aligned"])
            self.assertEqual(parity["bid_only_count"], 1)
            self.assertEqual(parity["ask_only_count"], 0)
            self.assertEqual(parity["matched_timestamp_rows"], 14)
            self.assertIn("open", parity["ohlc_bid_ask_comparison"])
            self.assertEqual(
                parity["ohlc_bid_ask_comparison"]["open"]["matched_rows"], 14)

    def test_root_cause_remains_blocked_unknown_even_with_shared_anomaly_pattern(self):
        with tempfile.TemporaryDirectory() as tmp:
            bid = Path(tmp) / "BID.csv"
            ask = Path(tmp) / "ASK.csv"
            self._write(bid)
            self._write(ask)
            bid_report = inspect_zero_volume(bid, "2015-07")
            ask_report = inspect_zero_volume(ask, "2015-07")
            parity = _timestamp_parity(bid_report, ask_report)
            assessment = assess_root_cause([bid_report, ask_report], parity)
            self.assertEqual(assessment["status"], "BLOCKED")
            self.assertEqual(assessment["verdict"], "UNKNOWN_WITH_PATTERN")
            self.assertEqual(assessment["shared_zero_volume_nonflat_timestamps"], 1)
            self.assertIn("independent provider/source provenance", assessment["reason"])


if __name__ == "__main__":
    unittest.main()
