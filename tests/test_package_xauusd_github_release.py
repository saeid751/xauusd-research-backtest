import tempfile
import unittest
from pathlib import Path

from scripts.package_xauusd_github_release import package_release_parts


class GitHubReleasePackagingTests(unittest.TestCase):
    def test_packages_flat_source_into_release_parts_and_verifies_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "xauusd_all"
            out = Path(tmp) / "release_assets"
            root.mkdir()
            (root / "bid.csv").write_bytes(b"bid-data")
            (root / "ask.csv").write_bytes(b"ask-data")
            result = package_release_parts(root, out, max_asset_bytes=4 * 1024 * 1024)
            self.assertEqual(result["status"], "RELEASE_ASSETS_PACKAGED")
            self.assertEqual(result["source_file_count"], 2)
            self.assertTrue((out / "release_manifest.json").is_file())
            self.assertTrue((out / "SHA256SUMS.txt").is_file())
            self.assertTrue((out / "xauusd_all_part_001.zip").is_file())

    def test_rejects_nested_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "xauusd_all"
            out = Path(tmp) / "release_assets"
            root.mkdir()
            (root / "a.csv").write_bytes(b"abc")
            (root / "nested").mkdir()
            with self.assertRaisesRegex(ValueError, "must be flat"):
                package_release_parts(root, out, max_asset_bytes=4 * 1024 * 1024)

    def test_rejects_single_file_above_asset_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "xauusd_all"
            out = Path(tmp) / "release_assets"
            root.mkdir()
            (root / "large.bin").write_bytes(b"x" * (2 * 1024 * 1024))
            with self.assertRaisesRegex(ValueError, "single file exceeds"):
                package_release_parts(root, out, max_asset_bytes=2 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
