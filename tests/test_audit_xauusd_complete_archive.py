import json
import math
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_xauusd_complete_archive as audit  # noqa: E402

HEADER = "timestamp,open,high,low,close,volume\n"
BASE_MS = 1_700_000_040_000  # minute-aligned epoch milliseconds


def write_csv(path: Path, lines: list[str], header: str = HEADER) -> None:
    path.write_text(header + "".join(lines), encoding="utf-8")


class OhlcvValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_valid_rows_and_volume_classes(self):
        path = self.dir / "valid.csv"
        ts = BASE_MS
        lines = [
            f"{ts},100.0,101.0,99.0,100.5,10.0\n",
            f"{ts + 60000},100.5,100.5,100.5,100.5,0\n",
            f"{ts + 120000},100.5,101.5,100.0,101.0,0\n",
            f"{ts + 180000},101.0,101.0,101.0,101.0,2.5\n",
        ]
        write_csv(path, lines)
        month = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m")
        res = audit.validate_csv_file(path, month, "BID")
        self.assertTrue(res["header_ok"])
        self.assertEqual(res["rows"], 4)
        self.assertEqual(res["valid_rows"], 4)
        self.assertEqual(res["error_total"], 0)
        self.assertEqual(res["zero_volume_rows"], 2)
        self.assertEqual(res["zero_volume_flat_rows"], 1)
        self.assertEqual(res["zero_volume_nonflat_rows"], 1)
        self.assertEqual(res["flat_positive_volume_rows"], 1)
        self.assertEqual(res["active_rows"], 2)
        self.assertEqual(res["duplicate_timestamps"], 0)
        self.assertEqual(res["out_of_order_timestamps"], 0)
        self.assertEqual(res["non_minute_timestamps"], 0)

    def test_all_structural_errors_are_detected(self):
        path = self.dir / "bad.csv"
        ts = BASE_MS
        lines = [
            f"{ts},100,101,99,100,1\n",
            f"{ts},100,101,99,100,1\n",  # exact duplicate
            f"{ts + 60000},100,101,99,100,1\n",  # exact duplicate
            f"{ts + 60000},101,102,100,101,1\n",  # duplicate ts, different row
            f"{ts},100,101,99,100,1\n",  # out of order
            f"{ts + 60500},100,101,99,100,1\n",  # not minute aligned
            f"{ts + 120000},nan,101,99,100,1\n",  # non-finite
            f"{ts + 180000},abc,101,99,100,1\n",  # non-numeric
            f"{ts + 240000},0,101,99,100,1\n",  # non-positive price
            f"{ts + 300000},100,99,99,100,1\n",  # high < open/close
            f"{ts + 360000},100,101,102,100,1\n",  # low > min(open,close,high)
            f"{ts + 420000},100,101,99,100,-5\n",  # negative volume
            f"{ts + 480000},100,101\n",  # field count
            "\n",  # blank line
            f"{ts + 540000},100,101,99,100,1,extra\n",  # field count
        ]
        write_csv(path, lines)
        month = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m")
        res = audit.validate_csv_file(path, month, "BID")
        expected = {
            "DUPLICATE_ROW": 1,
            "DUPLICATE_TIMESTAMP": 1,
            "TIMESTAMP_OUT_OF_ORDER": 1,
            "TIMESTAMP_NOT_MINUTE_ALIGNED": 1,
            "NON_FINITE_VALUE": 1,
            "NON_NUMERIC_VALUE": 1,
            "NON_POSITIVE_PRICE": 1,
            "OHLC_GEOMETRY": 3,
            "NEGATIVE_VOLUME": 1,
            "FIELD_COUNT": 2,
            "BLANK_LINE": 1,
        }
        for kind, count in expected.items():
            self.assertEqual(res["error_counts"].get(kind), count, kind)
        self.assertEqual(res["duplicate_timestamps"], 2)
        self.assertEqual(res["out_of_order_timestamps"], 1)
        self.assertGreaterEqual(res["error_total"], sum(expected.values()))

    def test_header_and_out_of_month(self):
        path = self.dir / "header.csv"
        ts = BASE_MS
        write_csv(path, [f"{ts},100,101,99,100,1\n"], header="time,open,high,low,close,volume\n")
        month = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m")
        res = audit.validate_csv_file(path, month, "ASK")
        self.assertFalse(res["header_ok"])
        self.assertEqual(res["error_counts"].get("HEADER_MISMATCH"), 1)
        write_csv(path, [f"{ts + 400 * 86400000},100,101,99,100,1\n"])
        res = audit.validate_csv_file(path, month, "ASK")
        self.assertEqual(res["error_counts"].get("TIMESTAMP_OUTSIDE_FILE_MONTH"), 1)

    def test_missing_header_is_detected(self):
        path = self.dir / "noheader.csv"
        ts = BASE_MS
        path.write_text(f"{ts},100,101,99,100,1\n", encoding="utf-8")
        month = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m")
        res = audit.validate_csv_file(path, month, "ASK")
        self.assertFalse(res["header_ok"])
        self.assertEqual(res["error_counts"].get("HEADER_MISMATCH"), 1)


class BidAskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def _validate(self, name, lines):
        path = self.dir / name
        write_csv(path, lines)
        month = datetime.fromtimestamp(BASE_MS / 1000, tz=timezone.utc).strftime("%Y-%m")
        res = audit.validate_csv_file(path, month, "BID")
        res["_timestamps_np"] = audit.np.asarray(res.pop("_timestamps"), dtype=audit.np.int64)
        res["_ohlc_np"] = tuple(audit.np.asarray(x, dtype=audit.np.float64) for x in res.pop("_ohlc"))
        return res

    def test_aligned_positive_spread(self):
        bid = self._validate("b.csv", [
            f"{BASE_MS},100,101,99,100,1\n",
            f"{BASE_MS + 60000},100,101,99,100,1\n",
        ])
        ask = self._validate("a.csv", [
            f"{BASE_MS},100.2,101.2,99.2,100.2,1\n",
            f"{BASE_MS + 60000},100.3,101.3,99.3,100.3,1\n",
        ])
        cross = audit.compare_bid_ask_arrays(bid, ask)
        self.assertTrue(cross["identical_timestamps"])
        self.assertEqual(cross["negative_spread_rows"], 0)
        self.assertEqual(cross["errors"], [])
        self.assertEqual(cross["zero_close_spread_rows"], 0)
        self.assertEqual(cross["volume_diff_rows"], 0)
        self.assertAlmostEqual(cross["min_close_spread"], 0.2)

    def test_negative_spread_and_ts_mismatch_are_detected(self):
        bid = self._validate("b.csv", [
            f"{BASE_MS},100,101,99,100,1\n",
            f"{BASE_MS + 60000},100,101,99,100,1\n",
        ])
        ask = self._validate("a.csv", [
            f"{BASE_MS},100.2,101.2,99.2,99.9,1\n",
            f"{BASE_MS + 60000},100.2,101.2,99.2,100.2,1\n",
        ])
        cross = audit.compare_bid_ask_arrays(bid, ask)
        self.assertEqual(cross["negative_spread_rows"], 1)
        self.assertEqual(cross["negative_spread_by_field"]["close"], 1)
        self.assertEqual(len(cross["errors"]), 1)
        ask2 = self._validate("a2.csv", [f"{BASE_MS},100.2,101.2,99.2,100.2,1\n"])
        cross2 = audit.compare_bid_ask_arrays(bid, ask2)
        self.assertFalse(cross2["identical_timestamps"])
        self.assertEqual(cross2["bid_only"], 1)
        self.assertEqual(len(cross2["errors"]), 1)


class SessionModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.cal = self.dir / "calendar"
        self.cal.mkdir()
        provider = {
            "calendar_scope": "query_window",
            "query_window_start_utc": "2020-01-01T00:00:00Z",
            "query_window_end_exclusive_utc": "2020-02-01T00:00:00Z",
            "source": "test provider calendar",
            "source_url": "https://example.test/calendar",
            "entries": [
                {"id": "new-year-2020", "start_utc": "2020-01-01T14:00:00Z",
                 "end_utc": "2020-01-01T23:00:00Z", "reason": "New Year's Day"},
                {"id": "midnight-close-2020", "start_utc": "2020-01-02T00:00:00Z",
                 "end_utc": "2020-01-02T03:00:00Z", "reason": "Special maintenance halt"},
            ],
        }
        (self.cal / "dukascopy_xauusd_breaks_test.json").write_text(json.dumps(provider), encoding="utf-8")
        overrides = {
            "entries": [
                {"id": "cme-test-close", "type": "close", "start_utc": "2020-12-25T14:00:00Z",
                 "end_utc": "2020-12-25T23:00:00Z", "reason": "Christmas Day", "source": "CME holiday calendar https://example.test/cme"},
                {"id": "archive-derived-close", "type": "close", "start_utc": "2020-07-04T13:00:00Z",
                 "end_utc": "2020-07-04T21:00:00Z", "reason": "Independence Day observed", "source": "Dukascopy XAUUSD M1 archive rows"},
                {"id": "truncate-test", "type": "truncate_provider_break", "provider_break_start_utc": "2020-01-02T00:00:00Z",
                 "corrected_end_utc": "2020-01-02T01:00:00Z", "reason": "test truncation", "source": "CME schedule https://example.test/cme"},
                {"id": "boundary-test", "type": "boundary_print", "timestamp_utc": "2020-12-25T13:45:00Z"},
            ]
        }
        (self.cal / "xauusd_documented_overrides_2026-12-16.json").write_text(json.dumps(overrides), encoding="utf-8")
        self.model = audit.SessionModel(self.cal)

    def _open(self, text):
        ts = pd.Timestamp(text).tz_convert("UTC")
        series = self.model.session_open_minute_series(ts, ts + pd.Timedelta("1min"))
        return int(series.iloc[0]) == 1

    def test_evidence_loading_and_truncation(self):
        self.assertEqual(len(self.model.provider_breaks), 2)
        self.assertEqual(len(self.model.documented_closures), 3)  # 2 close + 1 truncate record
        trunc = [x for x in self.model.effective_breaks if x["id"] == "midnight-close-2020"][0]
        self.assertEqual(trunc["end"].isoformat(), "2020-01-02T01:00:00+00:00")
        self.assertIn(audit.dt_to_ms(pd.Timestamp("2020-12-25T13:45:00Z")), self.model.boundary_prints)
        official = [x for x in self.model.documented_closures if x["id"] == "cme-test-close"][0]
        archive_derived = [x for x in self.model.documented_closures if x["id"] == "archive-derived-close"][0]
        self.assertTrue(official["official"])
        self.assertFalse(archive_derived["official"])
        self.assertEqual(official["category"], audit.CATEGORY_HOLIDAY)
        halt = [x for x in self.model.provider_breaks if x["id"] == "midnight-close-2020"][0]
        self.assertEqual(halt["category"], audit.CATEGORY_HALT)

    def test_launch_guard_and_daily_weekend_geometry(self):
        self.assertFalse(self._open("2011-04-10T21:59:00Z"))
        self.assertTrue(self._open("2011-04-10T22:00:00Z"))  # Sun 18:00 EDT
        self.assertTrue(self._open("2011-04-11T20:59:00Z"))
        self.assertFalse(self._open("2011-04-11T21:00:00Z"))  # Mon 17:00 EDT maintenance
        self.assertFalse(self._open("2011-04-11T21:59:00Z"))
        self.assertTrue(self._open("2011-04-11T22:00:00Z"))
        self.assertFalse(self._open("2011-04-16T00:00:00Z"))  # Saturday
        self.assertFalse(self._open("2011-04-17T21:59:00Z"))  # still Sunday filler
        self.assertTrue(self._open("2011-04-17T22:00:00Z"))

    def test_dst_modern_and_historical_rules(self):
        # 2026: DST starts Mar 8. Monday Mar 2 is EST, Monday Mar 9 is EDT.
        self.assertFalse(self._open("2026-03-02T22:00:00Z"))  # 17:00 EST
        self.assertFalse(self._open("2026-03-02T22:59:00Z"))
        self.assertTrue(self._open("2026-03-02T23:00:00Z"))   # 18:00 EST
        self.assertFalse(self._open("2026-03-09T21:00:00Z"))  # 17:00 EDT
        self.assertTrue(self._open("2026-03-09T22:00:00Z"))   # 18:00 EDT
        # 2006: DST started Apr 2 (pre-2007 rule). Monday Mar 13 is EST, Apr 3 is EDT.
        self.assertFalse(self._open("2006-03-13T22:00:00Z"))  # 17:00 EST
        self.assertTrue(self._open("2006-03-13T23:00:00Z"))   # 18:00 EST
        self.assertFalse(self._open("2006-04-03T21:00:00Z"))  # 17:00 EDT
        self.assertTrue(self._open("2006-04-03T22:00:00Z"))   # 18:00 EDT
        # 2006: DST ended Oct 29. Monday Oct 23 is EDT, Oct 30 is EST.
        self.assertTrue(self._open("2006-10-23T22:00:00Z"))   # 18:00 EDT
        self.assertFalse(self._open("2006-10-30T22:00:00Z"))  # 17:00 EST
        self.assertTrue(self._open("2006-10-30T23:00:00Z"))   # 18:00 EST

    def test_provider_breaks_holiday_fallback_and_overrides(self):
        self.assertFalse(self._open("2020-01-01T15:00:00Z"))  # provider break
        self.assertFalse(self._open("2020-01-02T00:30:00Z"))  # inside truncated break
        self.assertTrue(self._open("2020-01-02T01:00:00Z"))
        self.assertFalse(self._open("2020-12-25T15:00:00Z"))  # official override
        self.assertFalse(self._open("2020-07-04T15:00:00Z"))  # archive-derived close window
        # Outside provider coverage: US holiday fallback (2020-11-26 Thanksgiving 13:00-18:00 NY)
        self.assertFalse(self._open("2020-11-26T19:00:00Z"))
        self.assertTrue(self._open("2020-11-26T23:00:00Z"))

    def test_closure_summary_and_adjacency(self):
        # Weekend gap from Fri 2020-01-03 22:00 UTC to Sun 2020-01-05 23:00 UTC is closure.
        start = datetime(2020, 1, 3, 22, 0, tzinfo=timezone.utc)
        end = datetime(2020, 1, 5, 23, 0, tzinfo=timezone.utc)
        self.assertEqual(self.model.is_expected_regular_closure(start, end), "weekend")
        # Small hole inside Monday session is not a closure.
        self.assertIsNone(self.model.is_expected_regular_closure(
            datetime(2020, 1, 6, 10, 0, tzinfo=timezone.utc),
            datetime(2020, 1, 6, 10, 5, tzinfo=timezone.utc)))
        missing_start = audit.dt_to_ms(pd.Timestamp("2020-01-01T14:00:00Z"))
        missing_end = audit.dt_to_ms(pd.Timestamp("2020-01-01T13:59:00Z")) + 60000
        self.assertEqual(missing_start, missing_end)
        adj = self.model.is_adjacent_to_documented_closure(
            audit.dt_to_ms(pd.Timestamp("2020-01-01T13:59:00Z")),
            audit.dt_to_ms(pd.Timestamp("2020-01-01T14:00:00Z")))
        self.assertIsNotNone(adj)


class UtilityTests(unittest.TestCase):
    def test_month_list_and_windows(self):
        months = audit.month_list()
        self.assertEqual(len(months), 283)
        self.assertEqual(months[0], "2003-05")
        self.assertEqual(months[-1], "2026-11")
        self.assertEqual(audit.month_window_ms("2003-05")[0], audit.dt_to_ms(pd.Timestamp("2003-05-05T00:00:00Z")))
        self.assertEqual(audit.month_window_ms("2015-07")[1], audit.dt_to_ms(pd.Timestamp("2015-08-01T00:00:00Z")))

    def test_interval_helpers_and_run_split(self):
        ms = audit.ONE_MINUTE_MS
        layer = audit.merge_ms([(0, 3 * ms), (3 * ms, 5 * ms), (10 * ms, 12 * ms)])
        self.assertEqual(layer, [(0, 5 * ms), (10 * ms, 12 * ms)])
        remaining = audit.subtract_ms([(0, 15 * ms)], layer)
        self.assertEqual(remaining, [(5 * ms, 10 * ms), (12 * ms, 15 * ms)])
        self.assertEqual(audit.overlap_ms(remaining, layer), 0)
        runs = audit.split_runs_ms(audit.np.asarray([0, ms, 2 * ms, 5 * ms, 6 * ms], dtype=audit.np.int64))
        self.assertEqual(runs, [(0, 3 * ms), (5 * ms, 7 * ms)])

    def test_dst_transition_helper(self):
        t2026 = audit.dst_transitions_for_month(2026, 3)
        self.assertEqual(len(t2026), 1)
        self.assertEqual(t2026[0]["utc"], "2026-03-08T07:00:00Z")
        self.assertEqual(t2026[0]["kind"], "spring_forward")
        t2006 = audit.dst_transitions_for_month(2006, 4)
        self.assertEqual(t2006[0]["utc"], "2006-04-02T07:00:00Z")
        self.assertIn("pre-2007", t2006[0]["historical_rule"])
        t2006_fall = audit.dst_transitions_for_month(2006, 10)
        self.assertEqual(t2006_fall[0]["utc"], "2006-10-29T06:00:00Z")
        self.assertEqual(t2006_fall[0]["kind"], "fall_back")
        self.assertEqual(audit.dst_transitions_for_month(2026, 4), [])

    def test_source_official_and_holiday_text(self):
        self.assertTrue(audit.source_is_official("CME holiday calendar"))
        self.assertTrue(audit.source_is_official("note https://www.cmegroup.com/x"))
        self.assertFalse(audit.source_is_official("Dukascopy XAUUSD M1 archive: inferred from rows"))
        self.assertTrue(audit.is_holiday_text("Christmas Day"))
        self.assertTrue(audit.is_holiday_text("martin-luther-king-day"))
        self.assertFalse(audit.is_holiday_text("maintenance halt"))

    def test_real_calendar_evidence_files_present_and_consistent(self):
        model = audit.SessionModel(ROOT / "data" / "calendar")
        self.assertGreaterEqual(len(model.evidence_files), 3)
        self.assertEqual(len(model.provider_coverage), 1)
        self.assertEqual(model.provider_coverage[0][0].isoformat(), "2018-07-04T00:00:00+00:00")
        self.assertEqual(len(model.provider_breaks) >= 87, True)
        self.assertTrue(all(x["official"] for x in model.effective_breaks))
        self.assertEqual(model.overrides_path.name, "xauusd_documented_overrides_2026-12-16.json")
        # Known dated closure: 2026-01-01 New Year provider break.
        self.assertFalse(self._open(model, "2026-01-01T15:00:00Z"))

    @staticmethod
    def _open(model, text):
        ts = pd.Timestamp(text).tz_convert("UTC")
        return int(model.session_open_minute_series(ts, ts + pd.Timedelta("1min")).iloc[0]) == 1

    def test_parse_sha256sums(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "SHA256SUMS.txt"
            p.write_text("abc  one.csv\ndef  two.csv\n", encoding="utf-8")
            self.assertEqual(audit.parse_sha256sums(p), {"one.csv": "abc", "two.csv": "def"})


class LaunchBoundaryRegressionTests(unittest.TestCase):
    class _NoClosureModel:
        def is_adjacent_to_documented_closure(self, start_ms, end_ms):
            return None

    @staticmethod
    def _ms(text):
        return audit.dt_to_ms(pd.Timestamp(text))

    def test_month_regime_classification_uses_exact_launch_timestamp(self):
        launch = self._ms("2011-04-10T22:00:00Z")
        self.assertEqual(audit.month_regime_for_window(
            self._ms("2011-03-01T00:00:00Z"), self._ms("2011-04-01T00:00:00Z"), launch), audit.REGIME_PRE_LAUNCH)
        self.assertEqual(audit.month_regime_for_window(
            self._ms("2011-04-01T00:00:00Z"), self._ms("2011-05-01T00:00:00Z"), launch), audit.REGIME_TRANSITION)
        self.assertEqual(audit.month_regime_for_window(
            self._ms("2011-05-01T00:00:00Z"), self._ms("2011-06-01T00:00:00Z"), launch), audit.REGIME_LIVE)
        # A window ending exactly at launch is still pre-launch; starting exactly at launch is live.
        self.assertEqual(audit.month_regime_for_window(launch - 60000, launch, launch), audit.REGIME_PRE_LAUNCH)
        self.assertEqual(audit.month_regime_for_window(launch, launch + 60000, launch), audit.REGIME_LIVE)

    def test_run_crossing_launch_is_split_into_pre_and_post_segments(self):
        launch = self._ms("2011-04-10T22:00:00Z")
        minute = audit.ONE_MINUTE_MS
        self.assertEqual(
            audit.split_run_at_boundary(launch - 2 * minute, launch + 3 * minute, launch),
            [(launch - 2 * minute, launch), (launch, launch + 3 * minute)],
        )
        self.assertEqual(
            audit.split_run_at_boundary(launch - 3 * minute, launch - minute, launch),
            [(launch - 3 * minute, launch - minute)],
        )
        self.assertEqual(
            audit.split_run_at_boundary(launch + 1 * minute, launch + 4 * minute, launch),
            [(launch + 1 * minute, launch + 4 * minute)],
        )

    def test_april_2011_is_transition_and_missing_minute_is_postlaunch_active(self):
        launch = self._ms("2011-04-10T22:00:00Z")
        minute = audit.ONE_MINUTE_MS
        start_ms, end_ms = audit.month_window_ms("2011-04")
        expected = audit.np.asarray([
            launch - 2 * minute,
            launch - minute,
            launch,
            launch + minute,
            self._ms("2011-04-21T23:59:00Z"),
            self._ms("2011-04-22T00:00:00Z"),
        ], dtype=audit.np.int64)
        present = audit.np.asarray([True, True, True, True, False, True], dtype=bool)
        row = audit.build_monthly_row("2011-04", 2011, start_ms, end_ms, expected, present,
                                      self._NoClosureModel(), launch)
        self.assertEqual(row["regime"], audit.REGIME_TRANSITION)
        self.assertTrue(row["transition_month"])
        self.assertEqual(row["launch_boundary_utc"], "2011-04-10T22:00:00Z")
        self.assertEqual(row["expected_open_minutes"], 6)
        self.assertEqual(row["observed_expected_open_minutes"], 5)
        self.assertEqual(row["missing_expected_open_minutes"], 1)
        self.assertEqual(row["prelaunch_expected_open_minutes"], 2)
        self.assertEqual(row["prelaunch_observed_expected_open_minutes"], 2)
        self.assertEqual(row["prelaunch_missing_expected_open_minutes"], 0)
        self.assertEqual(row["postlaunch_expected_open_minutes"], 4)
        self.assertEqual(row["postlaunch_observed_expected_open_minutes"], 3)
        self.assertEqual(row["postlaunch_missing_expected_open_minutes"], 1)
        self.assertEqual(row["missing_cause_minutes"], {"ACTIVE_SESSION_MISSING": 1})
        self.assertEqual(row["prelaunch_missing_cause_minutes"], {})
        self.assertEqual(row["postlaunch_missing_cause_minutes"], {"ACTIVE_SESSION_MISSING": 1})
        self.assertEqual(row["final_status"], "INCOMPLETE_TRANSITION_REQUIRES_RECOVERY")
        self.assertEqual(len(row["missing_run_details"]), 1)
        missing = row["missing_run_details"][0]
        self.assertEqual(missing["phase"], "post_launch")
        self.assertEqual(missing["cause"], "ACTIVE_SESSION_MISSING")
        self.assertFalse(missing["split_at_launch"])
        self.assertEqual(missing["start_utc"], "2011-04-21T23:59:00Z")
        self.assertEqual(len(row["regime_segments"]), 2)
        pre_seg, post_seg = row["regime_segments"]
        self.assertEqual(pre_seg["phase"], "pre_launch")
        self.assertEqual(pre_seg["end_exclusive_utc"], "2011-04-10T22:00:00Z")
        self.assertEqual(pre_seg["missing_expected_open_minutes"], 0)
        self.assertEqual(post_seg["phase"], "post_launch")
        self.assertEqual(post_seg["start_utc"], "2011-04-10T22:00:00Z")
        self.assertEqual(post_seg["missing_expected_open_minutes"], 1)
        self.assertEqual(post_seg["missing_cause_minutes"], {"ACTIVE_SESSION_MISSING": 1})
        totals = audit.aggregate_monthly_totals([row])
        self.assertEqual(totals["missing_prelaunch_minutes"], 0)
        self.assertEqual(totals["missing_postlaunch_minutes"], 1)
        self.assertEqual(totals["missing_postlaunch_active_session_minutes"], 1)
        self.assertEqual(totals["missing_postlaunch_closure_boundary_minutes"], 0)
        self.assertEqual(totals["april_2011"]["postlaunch_active_session_missing_minutes"], 1)
        self.assertEqual(totals["april_2011"]["prelaunch_missing_expected_open_minutes"], 0)

    def test_run_crossing_launch_splits_missing_causes_by_phase(self):
        launch = self._ms("2011-04-10T22:00:00Z")
        minute = audit.ONE_MINUTE_MS
        start_ms, end_ms = audit.month_window_ms("2011-04")
        expected = audit.np.asarray([
            launch - 2 * minute, launch - minute, launch, launch + minute,
        ], dtype=audit.np.int64)
        present = audit.np.asarray([True, False, False, True], dtype=bool)
        row = audit.build_monthly_row("2011-04", 2011, start_ms, end_ms, expected, present,
                                      self._NoClosureModel(), launch)
        self.assertEqual(row["prelaunch_missing_expected_open_minutes"], 1)
        self.assertEqual(row["postlaunch_missing_expected_open_minutes"], 1)
        self.assertEqual(row["prelaunch_missing_cause_minutes"], {"PRE_LAUNCH_UNVERIFIED": 1})
        self.assertEqual(row["postlaunch_missing_cause_minutes"], {"ACTIVE_SESSION_MISSING": 1})
        self.assertEqual(row["missing_runs"], 1)
        self.assertEqual(len(row["missing_run_details"]), 2)
        self.assertTrue(all(d["split_at_launch"] for d in row["missing_run_details"]))
        self.assertEqual([d["phase"] for d in row["missing_run_details"]], ["pre_launch", "post_launch"])
        self.assertEqual([d["missing_minutes"] for d in row["missing_run_details"]], [1, 1])
        self.assertEqual(row["prelaunch_missing_runs"], 1)
        self.assertEqual(row["postlaunch_missing_runs"], 1)
        self.assertEqual(row["final_status"], "INCOMPLETE_TRANSITION_REQUIRES_RECOVERY")
        totals = audit.aggregate_monthly_totals([row])
        self.assertEqual(totals["missing_prelaunch_minutes"], 1)
        self.assertEqual(totals["missing_postlaunch_minutes"], 1)
        self.assertEqual(totals["missing_expected_open_minutes"], 2)
        self.assertEqual(totals["incomplete_prelaunch_months"], 0)
        self.assertEqual(totals["incomplete_transition_months"], 1)

    def test_prelaunch_month_missing_is_counted_as_prelaunch_unverified(self):
        launch = self._ms("2011-04-10T22:00:00Z")
        minute = audit.ONE_MINUTE_MS
        start_ms, end_ms = audit.month_window_ms("2011-03")
        expected = audit.np.asarray([
            self._ms("2011-03-01T00:00:00Z"), self._ms("2011-03-01T00:01:00Z"),
        ], dtype=audit.np.int64)
        present = audit.np.asarray([True, False], dtype=bool)
        row = audit.build_monthly_row("2011-03", 2011, start_ms, end_ms, expected, present,
                                      self._NoClosureModel(), launch)
        self.assertEqual(row["regime"], audit.REGIME_PRE_LAUNCH)
        self.assertFalse(row["transition_month"])
        self.assertEqual(row["prelaunch_missing_expected_open_minutes"], 1)
        self.assertEqual(row["postlaunch_missing_expected_open_minutes"], 0)
        self.assertEqual(row["postlaunch_expected_open_minutes"], 0)
        self.assertEqual(row["postlaunch_observed_expected_open_minutes"], 0)
        self.assertEqual(row["missing_cause_minutes"], {"PRE_LAUNCH_UNVERIFIED": 1})
        self.assertEqual(row["final_status"], "INCOMPLETE_PRE_LAUNCH_UNVERIFIED")
        totals = audit.aggregate_monthly_totals([row])
        self.assertEqual(totals["missing_prelaunch_minutes"], 1)
        self.assertEqual(totals["missing_postlaunch_minutes"], 0)
        self.assertEqual(totals["incomplete_prelaunch_months"], 1)
        self.assertEqual(totals["incomplete_transition_months"], 0)
        self.assertEqual(totals["incomplete_live_months"], 0)

    def test_session_end_1659_detection_and_tolerance(self):
        minute = audit.ONE_MINUTE_MS
        # Friday 2017-05-12 20:59 UTC = 16:59 America/New_York (EDT): last expected-open minute before Friday 17:00 close.
        start = self._ms("2017-05-12T20:59:00Z")
        self.assertTrue(audit.is_expected_open_at_session_end(start, start + minute))
        # Thursday 2018-03-29 20:59 UTC = 16:59 EDT before documented Good Friday closure.
        self.assertTrue(audit.is_expected_open_at_session_end(
            self._ms("2018-03-29T20:59:00Z"), self._ms("2018-03-29T21:00:00Z")))
        # Winter Friday 2011-11-25 21:59 UTC = 16:59 EST.
        self.assertTrue(audit.is_expected_open_at_session_end(
            self._ms("2011-11-25T21:59:00Z"), self._ms("2011-11-25T22:00:00Z")))
        # A 19:59 America/New_York minute (April 2011) is not a session-end minute.
        self.assertFalse(audit.is_expected_open_at_session_end(
            self._ms("2011-04-21T23:59:00Z"), self._ms("2011-04-22T00:00:00Z")))
        # A two-minute run is not the single 16:59-17:00 minute.
        self.assertFalse(audit.is_expected_open_at_session_end(
            self._ms("2013-05-24T20:58:00Z"), self._ms("2013-05-24T21:00:00Z")))

        model = audit.SessionModel(ROOT / "data" / "calendar")
        last_present = pd.Timestamp("2017-05-12T20:58:00Z").to_pydatetime()
        next_present = pd.Timestamp("2017-05-14T00:00:00Z").to_pydatetime()
        self.assertEqual(model.is_expected_regular_closure(last_present, next_present), "weekend")
        self.assertIsNone(model.is_expected_regular_closure(last_present, next_present, tolerance_minutes=0))

    def test_1659_missing_minute_is_independent_session_end_cause(self):
        minute = audit.ONE_MINUTE_MS
        start_ms, end_ms = audit.month_window_ms("2017-05")
        expected = audit.np.asarray([self._ms("2017-05-12T20:59:00Z")], dtype=audit.np.int64)
        present = audit.np.asarray([False], dtype=bool)
        row = audit.build_monthly_row("2017-05", 2017, start_ms, end_ms, expected, present,
                                      self._NoClosureModel())
        self.assertEqual(row["postlaunch_missing_cause_minutes"],
                         {audit.CAUSE_SESSION_END: 1})
        self.assertEqual(row["final_status"], "INCOMPLETE_REQUIRES_RECOVERY")
        detail = row["missing_run_details"][0]
        self.assertEqual(detail["cause"], audit.STATUS_SESSION_END)
        self.assertEqual(detail["session_end_status"], audit.STATUS_SESSION_END)
        self.assertTrue(detail["session_end_possible_data_gap"])
        self.assertIsNone(detail["adjacent_closure"])
        totals = audit.aggregate_monthly_totals([row])
        self.assertEqual(totals["missing_postlaunch_session_end_minutes"], 1)
        self.assertEqual(totals["missing_postlaunch_active_session_minutes"], 0)
        self.assertEqual(totals["missing_postlaunch_closure_boundary_minutes"], 0)
        self.assertEqual(totals["missing_expected_open_by_cause"], {audit.CAUSE_SESSION_END: 1})
        self.assertEqual(totals["missing_expected_open_minutes"], 1)

    def test_aggregate_rejects_unreconciled_phase_causes(self):
        start_ms, end_ms = audit.month_window_ms("2020-01")
        minute = audit.ONE_MINUTE_MS
        expected = audit.np.asarray([self._ms("2020-01-02T00:00:00Z")], dtype=audit.np.int64)
        present = audit.np.asarray([False], dtype=bool)
        row = audit.build_monthly_row("2020-01", 2020, start_ms, end_ms, expected, present,
                                      self._NoClosureModel())
        self.assertEqual(row["final_status"], "INCOMPLETE_REQUIRES_RECOVERY")
        row["prelaunch_missing_cause_minutes"] = {"PRE_LAUNCH_UNVERIFIED": 1}
        with self.assertRaises(ValueError):
            audit.aggregate_monthly_totals([row])


if __name__ == "__main__":
    unittest.main()
