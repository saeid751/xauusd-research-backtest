import gzip
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "iran"))
import tsetmc_market_archive as module


def write_verified_raw(root: Path, day: date, rows=None):
    rows = [] if rows is None else rows
    raw = json.dumps(
        {module.DAILY_MEMBER: rows}, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    compressed = gzip.compress(raw, compresslevel=6, mtime=0)
    path = root / str(day.year) / f"{day:%Y%m%d}.json.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(compressed)
    return {
        "date": day.strftime("%Y%m%d"),
        "status": "PASS" if rows else "NO_DATA",
        "raw_path": str(path),
        "raw_sha256": module.sha256(raw),
        "compressed_sha256": module.sha256(compressed),
    }


class ManifestTerminalGateTests(unittest.TestCase):
    def test_latest_manifest_entry_keeps_last_status_including_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.jsonl"
            lines = [
                {"date": "20260101", "status": "PASS"},
                {"date": "20260101", "status": "FAIL"},
            ]
            manifest.write_text(
                "".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8"
            )
            latest = module.load_latest_manifest_entries(manifest)
            self.assertEqual(latest["20260101"]["status"], "FAIL")

    def test_all_candidate_dates_need_verified_pass_or_no_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day_pass = date(2026, 1, 1)
            day_empty = date(2026, 1, 2)
            pass_entry = write_verified_raw(root, day_pass, rows=[{"insCode": "1"}])
            empty_entry = write_verified_raw(root, day_empty)
            latest = {
                day_pass.strftime("%Y%m%d"): pass_entry,
                day_empty.strftime("%Y%m%d"): empty_entry,
            }
            self.assertEqual(
                module.unresolved_candidate_dates([day_pass, day_empty], latest), []
            )

    def test_missing_or_failed_candidate_date_blocks_master_build(self):
        day1, day2 = date(2026, 1, 1), date(2026, 1, 2)
        latest = {
            day1.strftime("%Y%m%d"): {"date": "20260101", "status": "PASS"}
        }
        self.assertEqual(
            module.unresolved_candidate_dates([day1, day2], latest), ["20260101", "20260102"]
        )
        latest[day1.strftime("%Y%m%d")]["status"] = "FAIL"
        self.assertEqual(
            module.unresolved_candidate_dates([day1], latest), ["20260101"]
        )

    def test_corrupt_raw_artifact_blocks_candidate_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day = date(2026, 1, 1)
            entry = write_verified_raw(root, day)
            Path(entry["raw_path"]).write_bytes(b"corrupt")
            self.assertEqual(
                module.unresolved_candidate_dates([day], {entry["date"]: entry}),
                [entry["date"]],
            )

    def test_instrument_master_refuses_to_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "raw"
            root.mkdir()
            output = Path(tmp) / "master.jsonl"
            output.write_text("existing-probe-master\n", encoding="utf-8")
            with self.assertRaises(module.ExtractionError):
                module.build_instrument_master(root, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "existing-probe-master\n")


if __name__ == "__main__":
    unittest.main()
