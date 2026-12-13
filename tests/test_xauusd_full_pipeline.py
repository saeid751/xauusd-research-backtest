"""Synthetic tests for the full-archive audit, builder and validator logic."""
from __future__ import annotations

import importlib.util
import unittest
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = load("audit_full_m1", "audit_xauusd_full_m1.py")
build = load("build_full_tf", "build_xauusd_full_timeframes.py")
validate = load("validate_full_tf", "validate_xauusd_full_timeframes.py")


def synthetic_month(month: str = "2026-12", rows: int = 720) -> pd.DataFrame:
    index = pd.date_range(f"{month}-01T00:00:00Z", periods=rows, freq="1min")
    close = np.arange(rows, dtype="float64") + 3000.0
    frame = pd.DataFrame({
        "timestamp": index,
        "open": close,
        "high": close + 0.5,
        "low": close - 0.5,
        "close": close + 0.25,
        "volume": np.full(rows, 0.5),
    })
    frame.index = pd.DatetimeIndex(index, name="timestamp")
    return frame


class AggregationTests(unittest.TestCase):
    def test_validator_and_builder_agree_on_m5(self):
        frame = synthetic_month()
        from_validate = validate.derive(frame, "M5")
        from_build = build.bars_from(frame, "5min")
        pd.testing.assert_index_equal(from_validate.index, from_build.index)
        for col in ("open", "high", "low", "close", "volume"):
            np.testing.assert_allclose(from_validate[col].to_numpy(), from_build[col].to_numpy())

    def test_mn1_uses_utc_month_start(self):
        frame = synthetic_month()
        mn1 = validate.derive(frame, "MN1")
        self.assertEqual(len(mn1), 1)
        self.assertEqual(mn1.index[0], pd.Timestamp("2026-12-01", tz="UTC"))
        self.assertAlmostEqual(float(mn1["open"].iloc[0]), 3000.0)
        self.assertAlmostEqual(float(mn1["close"].iloc[0]), 3000.25 + 719)

    def test_w1_is_monday_anchored(self):
        frame = synthetic_month()
        w1 = validate.derive(frame, "W1")
        self.assertTrue((w1.index.dayofweek == 0).all())
        self.assertTrue((w1.index == w1.index.normalize()).all())

    def test_incomplete_bar_is_flagged_not_filled(self):
        frame = synthetic_month(rows=8)
        expected = pd.Series(1, index=pd.date_range("2026-12-01T00:00:00Z", periods=10, freq="1min"))
        bars = build.bars_from(frame, "5min")
        final = build.finalise(bars, build.expected_for_bars(expected, "5min"),
                               frame["close"].resample("5min", label="left", closed="left",
                                                      origin="epoch").count(), True)
        self.assertEqual(len(final), 2)
        self.assertEqual(int(final["is_complete"].sum()), 1)
        last = final.iloc[-1]
        self.assertFalse(bool(last["is_complete"]))
        self.assertTrue(bool(last["is_partial_month"]))
        self.assertEqual(int(last["source_m1_count"]), 3)
        self.assertEqual(int(last["expected_m1_count"]), 5)


class GapClassificationTests(unittest.TestCase):
    def test_weekend_gap_is_classified(self):
        holidays = audit.holiday_labels(2025, 2026)
        gap = audit.classify_gap(pd.Timestamp("2026-12-04T22:00:00Z"),
                                 pd.Timestamp("2026-12-06T23:00:00Z"), holidays)
        self.assertEqual(gap["kind"], "weekend_closure")
        self.assertGreater(gap["missing_minutes"], 0)

    def test_intraday_gap_is_classified(self):
        holidays = audit.holiday_labels(2025, 2026)
        gap = audit.classify_gap(pd.Timestamp("2026-12-08T10:00:00Z"),
                                 pd.Timestamp("2026-12-08T10:30:00Z"), holidays)
        self.assertEqual(gap["kind"], "intraday_break")
        self.assertEqual(gap["missing_minutes"], 29)

    def test_holiday_gap_is_classified(self):
        holidays = audit.holiday_labels(2026, 2026)
        gap = audit.classify_gap(pd.Timestamp("2026-12-24T23:59:00Z"),
                                 pd.Timestamp("2026-12-27T00:00:00Z"), holidays)
        self.assertEqual(gap["kind"], "holiday_closure")


class MonthAlignmentTests(unittest.TestCase):
    def test_out_of_month_rows_are_rejected(self):
        frame = synthetic_month(rows=5)
        out = frame.reset_index(drop=True).copy()
        out["timestamp"] = ((out["timestamp"] + pd.Timedelta(days=40)).astype("int64") // 10**6)
        tmp = Path("/tmp/xauusd_month_alignment_test.csv")
        out.to_csv(tmp, index=False)
        with self.assertRaises(ValueError):
            build.read_month(tmp, "2026-12")
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
