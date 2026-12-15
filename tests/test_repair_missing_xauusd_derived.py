from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts import repair_missing_xauusd_derived as repair


class DecemberSourceVariantTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.archive = Path(self.temp.name)
        self.original_archive = repair.ARCHIVE
        repair.ARCHIVE = self.archive
        self.manifest = {}

    def tearDown(self):
        repair.ARCHIVE = self.original_archive
        self.temp.cleanup()

    def _write_variant(self, side, suffix, minutes, mismatch_at=None):
        directory = self.archive / "raw" / "M1" / side
        directory.mkdir(parents=True, exist_ok=True)
        name = f"XAUUSD_2026-12_M1_{side}{suffix}.csv"
        path = directory / name
        rows = []
        origin = pd.Timestamp("2026-12-01T00:00:00Z")
        for minute in minutes:
            ts = origin + pd.Timedelta(minutes=minute)
            price = 2000.0 + minute
            close = price + 0.25
            if mismatch_at == minute:
                close += 0.1
            rows.append({
                "timestamp": int(ts.timestamp() * 1000),
                "open": price, "high": price + 1.0, "low": price - 1.0,
                "close": close, "volume": 1.0,
            })
        pd.DataFrame(rows).to_csv(path, index=False)
        rel = path.relative_to(self.archive).as_posix()
        self.manifest[rel] = {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size_bytes": path.stat().st_size,
        }
        return path

    def _make_pair(self, side, regular, partial, mismatch_at=None):
        self._write_variant(side, "", regular)
        self._write_variant(side, "_PARTIAL", partial, mismatch_at)

    def test_partial_superset_selected_when_both_sides_share_extra_timestamps(self):
        for side in ("BID", "ASK"):
            self._make_pair(side, [0, 1], [0, 1, 2])
        result = repair.compare_december_variants(self.manifest)
        self.assertTrue(result["safe_to_build_december_derived"])
        selected = result["selected_pair"]
        self.assertEqual(selected["bid_variant"], "PARTIAL")
        self.assertEqual(selected["ask_variant"], "PARTIAL")
        self.assertTrue(selected["bid_ask_index_match"])
        self.assertEqual(selected["paired_rows"], 3)

    def test_unmatched_partial_ask_rows_are_excluded_from_paired_bars(self):
        self._make_pair("BID", [0, 1], [0, 1])
        self._make_pair("ASK", [0, 1], [0, 1, 2, 3])
        result = repair.compare_december_variants(self.manifest)
        self.assertTrue(result["safe_to_build_december_derived"])
        selected = result["selected_pair"]
        self.assertEqual((selected["bid_variant"], selected["ask_variant"]), ("REGULAR", "REGULAR"))
        self.assertTrue(selected["bid_ask_index_match"])
        self.assertEqual(result["sides"]["ASK"]["partial_only_timestamps"], 2)
        self.assertEqual(len(selected["unmatched_partial_timestamps"]["ASK"]), 2)
        bid_path, ask_path, info = repair.choose_december_source_pair(self.manifest, result)
        self.assertTrue(bid_path.name.endswith("_BID.csv"))
        self.assertTrue(ask_path.name.endswith("_ASK.csv"))
        self.assertEqual(info["BID"]["rows"], info["ASK"]["rows"])

    def test_common_timestamp_conflict_excludes_partial_but_keeps_regular_pair(self):
        for side in ("BID", "ASK"):
            self._make_pair(side, [0, 1], [0, 1, 2], mismatch_at=1)
        result = repair.compare_december_variants(self.manifest)
        self.assertTrue(result["safe_to_build_december_derived"])
        selected = result["selected_pair"]
        self.assertEqual((selected["bid_variant"], selected["ask_variant"]), ("REGULAR", "REGULAR"))
        self.assertEqual(result["sides"]["BID"]["common_timestamp_rows_with_ohlcv_mismatch"], 1)
        self.assertEqual(result["sides"]["ASK"]["common_timestamp_rows_with_ohlcv_mismatch"], 1)

    def test_no_exact_bid_ask_variant_pair_blocks_automatic_selection(self):
        self._make_pair("BID", [0, 1], [0, 2])
        self._make_pair("ASK", [0, 3], [0, 4])
        result = repair.compare_december_variants(self.manifest)
        self.assertFalse(result["safe_to_build_december_derived"])
        self.assertIsNone(result["selected_pair"])
        with self.assertRaisesRegex(ValueError, "timestamp-aligned"):
            repair.choose_december_source_pair(self.manifest, result)

    def test_read_variant_returns_a_real_datetime_index(self):
        path = self._write_variant("BID", "", [0, 1])
        frame = repair.read_variant(path)
        self.assertIsInstance(frame.index, pd.DatetimeIndex)
        self.assertTrue(frame.index.is_monotonic_increasing)
        self.assertFalse(frame.index.has_duplicates)


if __name__ == "__main__":
    unittest.main()
