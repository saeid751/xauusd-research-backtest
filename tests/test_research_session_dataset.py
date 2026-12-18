from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from market_sessions import provider_boundary_partial_m1_slots, session_open_minute_series
from scripts import build_xauusd_research_session_dataset as builder


class ResearchSessionDatasetTests(unittest.TestCase):
    def write_side(self, root: Path, side: str, *, missing_expected: bool = False) -> Path:
        start = pd.Timestamp("2025-01-01T00:00:00Z")
        end = pd.Timestamp("2025-02-01T00:00:00Z")
        slots = session_open_minute_series(start, end)
        timestamps = list(slots.index[slots.astype(bool)])
        if missing_expected:
            timestamps.pop(100)
        offset = 0.2 if side == "ask" else 0.0
        rows = []
        for i, stamp in enumerate(timestamps):
            close = 2600 + i / 10000 + offset
            rows.append([int(stamp.timestamp() * 1000), close, close + 0.1,
                         close - 0.1, close, 1])
        # Two out-of-session source records: one expected flat placeholder and
        # one non-flat/positive-volume exception. Both must be excluded.
        for stamp, flat, volume in (
            (pd.Timestamp("2025-01-04T12:00:00Z"), True, 0),
            (pd.Timestamp("2025-01-04T12:01:00Z"), False, 1),
        ):
            close = 2600 + offset
            high = close if flat else close + 0.2
            rows.append([int(stamp.timestamp() * 1000), close, high,
                         close, close, volume])
        rows.sort(key=lambda row: row[0])
        path = root / side / f"xauusd-m1-{side}-2025-01-01-2025-02-01.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"]).to_csv(
            path, index=False
        )
        return path

    def test_build_and_verify_excludes_all_out_of_session_rows_without_touching_raw(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            sources = {side: self.write_side(raw, side) for side in ("bid", "ask")}
            before = {side: hashlib.sha256(path.read_bytes()).hexdigest()
                      for side, path in sources.items()}
            archive = root / "out" / "xauusd-2025-01-session.tar.gz"
            report = root / "reports" / "qc.md"

            manifest = builder.build("2025-01", raw, archive, report)
            self.assertTrue(manifest["research_eligible"])
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertEqual(manifest["provider_boundary_partial_m1_policy_version"], "minute_interval_overlap_v1")
            self.assertEqual(manifest["expected_session_minutes"], len(builder.expected_minutes("2025-01")) )
            for side in ("bid", "ask"):
                detail = manifest["files"][side]
                self.assertEqual(detail["source_out_of_session_rows_excluded"], 2)
                self.assertEqual(detail["excluded_flat_zero_volume_rows"], 1)
                self.assertEqual(detail["excluded_nonflat_or_nonzero_volume_rows"], 1)
                self.assertEqual(detail["research_rows"], len(builder.expected_minutes("2025-01")))
                self.assertEqual(hashlib.sha256(sources[side].read_bytes()).hexdigest(), before[side])

            verified = builder.verify(archive, "2025-01", raw_root=raw)
            self.assertTrue(verified["research_eligible"])
            self.assertIn("All out-of-session rows are excluded", report.read_text(encoding="utf-8"))


    def test_provider_boundary_partial_m1_rows_are_excluded_and_reported_separately(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            start = pd.Timestamp("2026-11-01T00:00:00Z")
            end = pd.Timestamp("2026-12-01T00:00:00Z")
            slots = session_open_minute_series(start, end)
            timestamps = list(slots.index[slots.astype(bool)])
            timestamps.extend(provider_boundary_partial_m1_slots(start, end))
            timestamps.sort()
            sources = {}
            for side in ("bid", "ask"):
                offset = 0.5 if side == "ask" else 0.0
                rows = []
                for i, stamp in enumerate(timestamps):
                    close = 3600.0 + i / 10000 + offset
                    rows.append([int(stamp.timestamp() * 1000), close, close + 0.2,
                                 close - 0.2, close + 0.05, 1.0])
                path = raw / side / f"xauusd-m1-{side}-2026-11-01-2026-12-01.csv"
                path.parent.mkdir(parents=True, exist_ok=True)
                pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"]).to_csv(
                    path, index=False
                )
                sources[side] = path

            archive = root / "out" / "xauusd-2026-11-session.tar.gz"
            manifest = builder.build("2026-11", raw, archive, root / "qc.md")
            self.assertTrue(manifest["research_eligible"])
            self.assertEqual(manifest["expected_session_minutes"], len(slots[slots.astype(bool)]))
            for side in ("bid", "ask"):
                detail = manifest["files"][side]
                self.assertEqual(detail["excluded_provider_boundary_partial_m1_rows"], 2)
                self.assertEqual(detail["excluded_provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows"], 2)
                self.assertEqual(detail["excluded_nonflat_or_nonzero_volume_rows"], 0)
                self.assertEqual(detail["research_rows"], len(slots[slots.astype(bool)]))
            verified = builder.verify(archive, "2026-11", raw_root=raw)
            self.assertTrue(verified["research_eligible"])

    def test_builder_runs_as_standalone_script_from_repository_root(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "build_xauusd_research_session_dataset.py"
        result = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--verify-archive", result.stdout)

    def test_source_lineage_mismatch_blocks_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            source = self.write_side(raw, "bid")
            self.write_side(raw, "ask")
            archive = root / "out" / "session.tar.gz"
            builder.build("2025-01", raw, archive, root / "qc.md")
            source.write_bytes(source.read_bytes() + b"\\n")
            with self.assertRaisesRegex(ValueError, "raw source checksum/size differs"):
                builder.verify(archive, "2025-01", raw_root=raw)

    def test_shared_missing_session_minute_is_documented_without_synthesis(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid", missing_expected=True)
            self.write_side(raw, "ask", missing_expected=True)
            manifest = builder.build("2025-01", raw, root / "out.tar.gz", root / "qc.md")
            self.assertEqual(manifest["missing_expected_session_minutes"], 1)
            self.assertAlmostEqual(manifest["session_coverage"],
                                   (manifest["expected_session_minutes"] - 1) / manifest["expected_session_minutes"])
            verified = builder.verify(root / "out.tar.gz", "2025-01", raw_root=raw)
            self.assertEqual(verified["missing_expected_session_minutes"], 1)

    def test_bid_ask_missing_timestamp_mismatch_blocks_dataset_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid", missing_expected=True)
            self.write_side(raw, "ask")
            with self.assertRaisesRegex(ValueError, "timestamps are not exactly aligned"):
                builder.build("2025-01", raw, root / "out.tar.gz", root / "qc.md")


if __name__ == "__main__":
    unittest.main()
