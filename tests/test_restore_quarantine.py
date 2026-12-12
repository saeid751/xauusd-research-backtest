import hashlib
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from scripts.restore_xauusd_quarantine import restore


class RestoreQuarantineTests(unittest.TestCase):
    def make_archive(self, root: Path, month="2018-02"):
        start_year, start_month = map(int, month.split("-"))
        if start_month == 12:
            end = f"{start_year + 1}-01-01"
        else:
            end = f"{start_year}-{start_month + 1:02d}-01"
        start = f"{month}-01"
        payloads = {
            "bid": b"timestamp,open,high,low,close,volume\n1517443200000,1300,1301,1299,1300,1\n",
            "ask": b"timestamp,open,high,low,close,volume\n1517443200000,1300.5,1301.5,1299.5,1300.5,1\n",
        }
        records = {}
        for side, data in payloads.items():
            name = f"xauusd-m1-{side}-{start}-{end}.csv"
            records[side] = {
                "archive_name": f"raw/{side}/{name}",
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        manifest = {
            "month": month,
            "status": "QC_FAILED_QUARANTINE",
            "research_eligible": False,
            "sides": records,
        }
        archive = root / f"xauusd-{month}-quarantine.tar.gz"
        with tarfile.open(archive, "w:gz") as tf:
            encoded = json.dumps(manifest).encode()
            info = tarfile.TarInfo("manifest.json")
            info.size = len(encoded)
            tf.addfile(info, io.BytesIO(encoded))
            for side, data in payloads.items():
                name = records[side]["archive_name"]
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
        return archive, payloads, records

    def test_restore_preserves_exact_source_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive, payloads, records = self.make_archive(root)
            report = restore(archive, "2018-02", root / "raw")
            self.assertEqual(report["status"], "RESTORE_VERIFIED")
            self.assertFalse(report["research_eligible"])
            for side in ("bid", "ask"):
                target = root / "raw" / side / Path(records[side]["archive_name"]).name
                self.assertEqual(target.read_bytes(), payloads[side])
                self.assertEqual(report["sides"][side]["sha256"], records[side]["sha256"])

    def test_different_existing_file_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive, payloads, records = self.make_archive(root)
            target = root / "raw" / "bid" / Path(records["bid"]["archive_name"]).name
            target.parent.mkdir(parents=True)
            target.write_bytes(b"keep existing")
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                restore(archive, "2018-02", root / "raw")
            self.assertEqual(target.read_bytes(), b"keep existing")

    def test_month_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive, _payloads, _records = self.make_archive(root)
            with self.assertRaisesRegex(ValueError, "does not match requested"):
                restore(archive, "2019-03", root / "raw")


if __name__ == "__main__":
    unittest.main()
