import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from preflight_metafibo_v2_dataset import audit_dataset


class PreflightTests(unittest.TestCase):
    def _fixture(self, root: Path):
        (root / "year=2020/month=01").mkdir(parents=True)
        bid=b"bid-test"; ask=b"ask-test"
        (root / "year=2020/month=01/bid.parquet").write_bytes(bid)
        (root / "year=2020/month=01/ask.parquet").write_bytes(ask)
        manifest={
            "dataset":"XAUUSD_RESEARCH_CLEAN_V2","version":"v2",
            "dataset_fingerprint_sha256":"test-fingerprint",
            "included_months":["2020-01"],
            "months":[{
                "month":"2020-01","status":"PASS","missing_expected_open_minutes":0,
                "bid":{"path":"year=2020/month=01/bid.parquet","rows":3,"bytes":len(bid),"sha256":hashlib.sha256(bid).hexdigest()},
                "ask":{"path":"year=2020/month=01/ask.parquet","rows":3,"bytes":len(ask),"sha256":hashlib.sha256(ask).hexdigest()}
            }]
        }
        (root/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")

    def test_metadata_preflight_passes_without_hashing(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self._fixture(root)
            result=audit_dataset(root,expected_fingerprint="test-fingerprint",expected_months=1,expected_parquet_files=2,expected_parquet_bytes=16,expected_rows_per_side=3)
            self.assertEqual(result["status"],"PASS")
            self.assertFalse(result["sha256_verified"])
            self.assertEqual(result["parquet_files_found"],2)

    def test_hash_verification_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self._fixture(root)
            result=audit_dataset(root,expected_fingerprint="test-fingerprint",expected_months=1,expected_parquet_files=2,expected_parquet_bytes=16,expected_rows_per_side=3,verify_sha256=True)
            self.assertEqual(result["status"],"PASS")

    def test_missing_file_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); self._fixture(root)
            (root/"year=2020/month=01/ask.parquet").unlink()
            result=audit_dataset(root,expected_fingerprint="test-fingerprint",expected_months=1,expected_parquet_files=2,expected_parquet_bytes=16,expected_rows_per_side=3)
            self.assertEqual(result["status"],"FAIL")
            self.assertTrue(any("file missing" in x for x in result["errors"]))


if __name__ == "__main__":
    unittest.main()
