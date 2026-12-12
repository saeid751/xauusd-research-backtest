from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.audit_xauusd_raw_m1_gaps import audit
from market_sessions import session_open_minute_series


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
                "volume": 0.0,
            })
            frame.to_csv(root / f"XAUUSD_2025-03_M1_{side}.csv", index=False)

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
            self.assertEqual(bid["missing_expected_open_m1_runs"][0]["classification"],
                             "UNCLASSIFIED_EXPECTED_OPEN_SOURCE_GAP")

    def test_side_only_missing_minute_is_reported_as_bid_ask_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_month(root, drop_ask=(100,))
            result = audit(root, "2025-03", "2025-04")
            self.assertEqual(result["archive_source_audit_status"], "BLOCKED")
            self.assertEqual(result["totals_by_side"], {"BID": 0, "ASK": 1})
            self.assertEqual(result["bid_ask_unmatched_timestamps"], 1)


if __name__ == "__main__":
    unittest.main()
