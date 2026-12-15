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
                "open": price,
                "high": price + 1.0,
                "low": price - 1.0,
                "close": close,
                "volume": 1.0,
            })
        pd.DataFrame(rows).to_csv(path, index=False)
        rel = path.relative_to(self.archive).as_posix()
        return rel, {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size_bytes": path.stat().st_size,
        }

    def _pair(self, side, regular, partial, mismatch_at=None):
        manifest = {}
        rel, entry = self._write_variant(side, "", regular)
        manifest[rel] = entry
        rel, entry = self._write_variant(side, "_PARTIAL", partial, mismatch_at)
        manifest[rel] = entry
        return manifest

    def test_nested_identical_variants_select_safe_superset(self):
        manifest = {}
        for side in ("BID", "ASK"):
            manifest.update(self._pair(side, [0, 1], [0, 1, 2]))
        result = repair.compare_december_variants(manifest)
        self.assertTrue(result["safe_to_build_december_derived"])
        for side in ("BID", "ASK"):
            item = result["sides"][side]
            self.assertEqual(item["status"], "SAFE_TO_SELECT_SUPERSET")
            self.assertEqual(item["regular_only_timestamps"], 0)
            self.assertEqual(item["partial_only_timestamps"], 1)
            self.assertEqual(item["common_timestamp_rows_with_ohlcv_mismatch"], 0)

    def test_common_timestamp_ohlcv_conflict_blocks_automatic_selection(self):
        manifest = {}
        for side in ("BID", "ASK"):
            manifest.update(self._pair(side, [0, 1], [0, 1, 2], mismatch_at=1))
        result = repair.compare_december_variants(manifest)
        self.assertFalse(result["safe_to_build_december_derived"])
        for side in ("BID", "ASK"):
            self.assertEqual(
                result["sides"][side]["status"],
                "CONFLICT_REQUIRES_PROVENANCE_REVIEW",
            )
            self.assertEqual(
                result["sides"][side]["common_timestamp_rows_with_ohlcv_mismatch"],
                1,
            )

    def test_non_nested_variants_block_automatic_selection(self):
        manifest = {}
        for side in ("BID", "ASK"):
            manifest.update(self._pair(side, [0, 1], [0, 2]))
        result = repair.compare_december_variants(manifest)
        self.assertFalse(result["safe_to_build_december_derived"])
        self.assertTrue(all(
            item["status"] == "CONFLICT_REQUIRES_PROVENANCE_REVIEW"
            for item in result["sides"].values()
        ))

    def test_source_selector_chooses_hash_verified_superset(self):
        manifest = self._pair("BID", [0, 1], [0, 1, 2])
        chosen, info = repair.choose_source_variant("2026-12", "BID", manifest)
        self.assertEqual(chosen.name, "XAUUSD_2026-12_M1_BID_PARTIAL.csv")
        self.assertEqual(info["rows"], 3)
        self.assertEqual(info["sha256"], manifest[info["path"]]["sha256"])


if __name__ == "__main__":
    unittest.main()
