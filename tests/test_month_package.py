from __future__ import annotations

import csv
import io
import json
import tarfile
import hashlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from scripts import package_xauusd_month as package
from market_sessions import provider_boundary_partial_m1_slots, session_open_minute_series


class MonthlyBundleTests(unittest.TestCase):
    def write_side(
        self,
        root: Path,
        side: str,
        rows: int | None = None,
        include_out_of_session_flat: bool = False,
        omit_expected_timestamp: str | None = None,
    ) -> Path:
        start = pd.Timestamp("2025-01-01T00:00:00Z")
        end = pd.Timestamp("2025-02-01T00:00:00Z")
        expected = session_open_minute_series(start, end)
        timestamps = expected.index[expected.astype(bool)]
        if omit_expected_timestamp is not None:
            timestamps = timestamps.delete(timestamps.get_loc(pd.Timestamp(omit_expected_timestamp)))
        if rows is not None:
            timestamps = timestamps[:rows]
        path = root / side / f"xauusd-m1-{side}-2025-01-01-2025-02-01.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        records = []
        side_offset = 0.5 if side == "ask" else 0.0
        for i, stamp in enumerate(timestamps):
            ts = int(stamp.timestamp() * 1000)
            close = 2600.0 + i / 1000 + side_offset
            records.append([ts, close, close + 0.1, close - 0.1, close, 1])
        if include_out_of_session_flat:
            stamp = pd.Timestamp("2025-01-04T12:00:00Z")
            ts = int(stamp.timestamp() * 1000)
            close = 2600.0 + side_offset
            records.append([ts, close, close, close, close, 0])
        records.sort(key=lambda row: row[0])
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            writer.writerows(records)
        return path


    def write_november_2026_side(self, root: Path, side: str) -> Path:
        start = pd.Timestamp("2026-11-01T00:00:00Z")
        end = pd.Timestamp("2026-12-01T00:00:00Z")
        slots = session_open_minute_series(start, end)
        timestamps = list(slots.index[slots.astype(bool)])
        boundary = list(provider_boundary_partial_m1_slots(start, end))
        timestamps.extend(boundary)
        timestamps.sort()
        path = root / side / f"xauusd-m1-{side}-2026-11-01-2026-12-01.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        offset = 0.5 if side == "ask" else 0.0
        rows = []
        for i, stamp in enumerate(timestamps):
            close = 3600.0 + i / 10000 + offset
            rows.append([int(stamp.timestamp() * 1000), close, close + 0.2,
                         close - 0.2, close + 0.05, 1.0])
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            writer.writerows(rows)
        return path

    def test_provider_boundary_partial_rows_are_separate_from_raw_review_exceptions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            bid = self.write_november_2026_side(raw, "bid")
            ask = self.write_november_2026_side(raw, "ask")
            _, bid_detail = package.inspect_csv(bid, "2026-11", "bid")
            _, ask_detail = package.inspect_csv(ask, "2026-11", "ask")
            for detail in (bid_detail, ask_detail):
                self.assertEqual(detail["provider_boundary_partial_m1_rows"], 2)
                self.assertEqual(detail["provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows"], 2)
                self.assertEqual(detail["out_of_session_nonflat_or_nonzero_volume_rows"], 0)
                self.assertEqual(detail["missing_expected_open_minutes"], 0)

            manifest, _ = package.build_manifest("2026-11", raw, 10_000)
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertTrue(manifest["research_eligible"])
            self.assertTrue(manifest["strict_research_eligible"])
            self.assertEqual(manifest["files"]["bid"]["provider_boundary_partial_m1_rows"], 2)
            self.assertEqual(manifest["files"]["ask"]["provider_boundary_partial_m1_rows"], 2)

    def test_short_sample_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(root, "bid", rows=20)
            with self.assertRaisesRegex(ValueError, "minimum is"):
                package.inspect_csv(path, "2025-01", "bid")

    def test_bundle_round_trip_and_checksum(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            bid = self.write_side(raw, "bid")
            ask = self.write_side(raw, "ask")
            bundle = root / "out" / "xauusd-2025-01.tar.gz"
            manifest = package.write_bundle("2025-01", raw, bundle, 10_000)
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertEqual(manifest["bid_ask"]["negative_spread_rows"], 0)
            self.assertTrue(manifest["research_eligible"])
            self.assertTrue(manifest["strict_research_eligible"])
            self.assertEqual(manifest["research_readiness"], "STRICT_READY")
            self.assertEqual(manifest["provider_boundary_partial_m1_policy_version"], "minute_interval_overlap_v1")
            restore = root / "restored"
            restored = package.restore_bundle(bundle, "2025-01", restore, 10_000)
            for side, source in (("bid", bid), ("ask", ask)):
                name = source.name
                actual = restore / side / name
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                                 hashlib.sha256(actual.read_bytes()).hexdigest())
            self.assertEqual(restored["month"], "2025-01")

    def test_zero_volume_flat_rows_outside_session_are_retained(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.write_side(
                root, "bid", include_out_of_session_flat=True
            )
            frame, detail = package.inspect_csv(path, "2025-01", "bid")
            self.assertEqual(len(frame), detail["rows"])
            self.assertEqual(detail["out_of_session_rows"], 1)
            self.assertEqual(detail["out_of_session_flat_zero_volume_rows"], 1)

    def test_nonflat_or_positive_volume_out_of_session_rows_are_flagged_not_certified(self):
        for mutation in ("nonflat", "positive_volume"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                path = self.write_side(
                    root, "bid", include_out_of_session_flat=True
                )
                frame = pd.read_csv(path)
                outside_ts = int(pd.Timestamp("2025-01-04T12:00:00Z").timestamp() * 1000)
                row_mask = frame["timestamp"].eq(outside_ts)
                if mutation == "nonflat":
                    frame.loc[row_mask, "high"] += 0.1
                else:
                    frame.loc[row_mask, "volume"] = 1
                frame.to_csv(path, index=False)
                _, detail = package.inspect_csv(path, "2025-01", "bid")
                self.assertEqual(detail["out_of_session_nonflat_or_nonzero_volume_rows"], 1)

    def test_session_exception_raw_bundle_round_trip_is_not_research_eligible(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            source_files = {}
            outside_ts = int(pd.Timestamp("2025-01-04T12:00:00Z").timestamp() * 1000)
            for side in ("bid", "ask"):
                path = self.write_side(raw, side, include_out_of_session_flat=True)
                frame = pd.read_csv(path)
                mask = frame["timestamp"].eq(outside_ts)
                frame.loc[mask, "high"] += 0.1
                frame.loc[mask, "volume"] = 1
                frame.to_csv(path, index=False)
                source_files[side] = path.read_bytes()

            bundle = root / "out" / "xauusd-2025-01.tar.gz"
            manifest = package.write_bundle("2025-01", raw, bundle, 10_000)
            self.assertEqual(manifest["status"], "RAW_ARCHIVED_REVIEW_REQUIRED")
            self.assertFalse(manifest["research_eligible"])
            self.assertFalse(manifest["strict_research_eligible"])
            self.assertEqual(manifest["research_readiness"], "REVIEW_REQUIRED")
            verified, members = package.verify_bundle(bundle, "2025-01", 10_000)
            self.assertEqual(verified["status"], "RAW_ARCHIVED_REVIEW_REQUIRED")
            for side in ("bid", "ask"):
                name = verified["files"][side]["file"]
                self.assertEqual(members[f"{side}/{name}"], source_files[side])
                self.assertEqual(
                    verified["files"][side]["out_of_session_nonflat_or_nonzero_volume_rows"], 1
                )


    def test_missing_expected_minute_blocks_strict_research_eligibility_but_preserves_raw_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            missing = "2025-01-15T15:00:00Z"
            source_files = {}
            for side in ("bid", "ask"):
                path = self.write_side(raw, side, omit_expected_timestamp=missing)
                source_files[side] = path.read_bytes()

            bundle = root / "out" / "xauusd-2025-01.tar.gz"
            manifest = package.write_bundle("2025-01", raw, bundle, 10_000)
            self.assertEqual(manifest["status"], "QC_PASSED")
            self.assertEqual(manifest["files"]["bid"]["missing_expected_open_minutes"], 1)
            self.assertEqual(manifest["files"]["ask"]["missing_expected_open_minutes"], 1)
            self.assertFalse(manifest["research_eligible"])
            self.assertFalse(manifest["strict_research_eligible"])
            self.assertEqual(manifest["research_readiness"], "REVIEW_REQUIRED")

            verified, members = package.verify_bundle(bundle, "2025-01", 10_000)
            self.assertFalse(verified["strict_research_eligible"])
            for side in ("bid", "ask"):
                name = verified["files"][side]["file"]
                self.assertEqual(members[f"{side}/{name}"], source_files[side])


    def test_legacy_raw_bundle_verifies_file_integrity_without_reinterpreting_old_session_counters(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid")
            self.write_side(raw, "ask")
            current_bundle = root / "current.tar.gz"
            package.write_bundle("2025-01", raw, current_bundle, 10_000)

            members = {}
            with tarfile.open(current_bundle, "r:gz") as archive:
                for member in archive.getmembers():
                    stream = archive.extractfile(member)
                    members[member.name] = stream.read()

            legacy = json.loads(members["manifest.json"].decode("utf-8"))
            legacy.pop("session_calendar_version", None)
            legacy.pop("session_calendar_source", None)
            legacy.pop("provider_boundary_partial_m1_policy_version", None)
            for side in ("bid", "ask"):
                legacy["files"][side].pop("provider_boundary_partial_m1_rows", None)
                legacy["files"][side].pop("provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows", None)
            legacy.pop("strict_research_eligible", None)
            legacy.pop("research_readiness", None)
            legacy["files"]["bid"]["out_of_session_nonflat_or_nonzero_volume_rows"] = 1
            legacy["status"] = "RAW_ARCHIVED_REVIEW_REQUIRED"
            legacy["research_eligible"] = False
            members["manifest.json"] = json.dumps(legacy).encode("utf-8")

            legacy_bundle = root / "legacy.tar.gz"
            with tarfile.open(legacy_bundle, "w:gz") as archive:
                for name, payload in members.items():
                    info = tarfile.TarInfo(name)
                    info.size = len(payload)
                    archive.addfile(info, io.BytesIO(payload))

            verified, restored_members = package.verify_bundle(legacy_bundle, "2025-01", 10_000)
            self.assertEqual(verified["status"], "RAW_ARCHIVED_REVIEW_REQUIRED")
            self.assertEqual(restored_members["bid/" + legacy["files"]["bid"]["file"]],
                             members["bid/" + legacy["files"]["bid"]["file"]])

    def test_restore_refuses_to_overwrite_different_raw_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / "raw"
            self.write_side(raw, "bid")
            self.write_side(raw, "ask")
            bundle = root / "bundle.tar.gz"
            package.write_bundle("2025-01", raw, bundle, 10_000)
            restore = root / "restore"
            package.restore_bundle(bundle, "2025-01", restore, 10_000)
            target = restore / "bid" / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            target.write_text("different", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                package.restore_bundle(bundle, "2025-01", restore, 10_000)


if __name__ == "__main__":
    unittest.main()
