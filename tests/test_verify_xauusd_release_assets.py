from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from scripts import verify_xauusd_release_assets as V


class TestClassify(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(V.classify_asset("xauusd-2026-03-bid.csv"), "bid")
        self.assertEqual(V.classify_asset("xauusd-2026-03-ask.csv"), "ask")
        self.assertEqual(V.classify_asset("foo.tar.gz"), "unknown")


class TestFilter(unittest.TestCase):
    def test_filter_prefix_and_months(self):
        releases = [
            {"tag_name": "xauusd-data-2026-03-2026-03-01-2026-04-01-v1", "assets": []},
            {"tag_name": "xauusd-data-2026-04-2026-04-01-2026-05-01-v1", "assets": []},
            {"tag_name": "other-tag", "assets": []},
        ]
        out = V.filter_releases(releases, "xauusd-data-", ["2026-03"])
        self.assertEqual(len(out), 1)
        self.assertIn("2026-03", out[0]["tag_name"])


class TestExtract(unittest.TestCase):
    def test_extract_assets(self):
        rel = {
            "tag_name": "xauusd-data-2026-03-foo",
            "name": "March",
            "published_at": "2026-03-01T00:00:00Z",
            "assets": [
                {"name": "bid.csv", "size": 100, "browser_download_url": "http://x/bid.csv",
                 "digest": "sha256:abc", "content_type": "text/csv"},
                {"name": "ask.csv", "size": 200, "browser_download_url": "http://x/ask.csv",
                 "digest": "sha256:def", "content_type": "text/csv"},
            ],
        }
        assets = V.extract_assets(rel)
        self.assertEqual(len(assets), 2)
        self.assertEqual(assets[0]["kind"], "bid")
        self.assertEqual(assets[0]["digest"], "abc")
        self.assertEqual(assets[1]["size"], 200)


class TestShaAndVerify(unittest.TestCase):
    def test_sha256_file(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "f.txt"
            p.write_bytes(b"hello")
            self.assertEqual(V.sha256_file(p), hashlib.sha256(b"hello").hexdigest())

    def test_verify_local_missing(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "missing"
            r = V.verify_local(p, 5, "abc")
            self.assertFalse(r["valid"])
            self.assertFalse(r["exists"])

    def test_verify_local_valid(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "f"
            p.write_bytes(b"hello")
            sha = hashlib.sha256(b"hello").hexdigest()
            r = V.verify_local(p, 5, sha)
            self.assertTrue(r["valid"])

    def test_verify_local_wrong_size(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "f"
            p.write_bytes(b"hello")
            sha = hashlib.sha256(b"hello").hexdigest()
            r = V.verify_local(p, 999, sha)
            self.assertFalse(r["valid"])
            self.assertFalse(r["size_ok"])


class TestDownload(unittest.TestCase):
    def _asset(self, data: bytes, sha: str, size: int, url="http://x/f"):
        return {"name": "f", "asset_name": "f", "size": size, "digest": sha,
                "download_url": url, "tag": "t"}

    def test_skip_if_valid(self):
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t) / "f"
            data = b"hello"
            dest.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            asset = self._asset(data, sha, len(data))
            res = V.download_asset(asset, dest, None)
            self.assertEqual(res["status"], "skipped_valid")

    def test_download_and_verify(self):
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t) / "sub" / "f"
            data = b"hello world"
            sha = hashlib.sha256(data).hexdigest()
            asset = self._asset(data, sha, len(data))
            # mock urlopen
            cm = MagicMock()
            cm.__enter__.return_value.read.side_effect = [data, b""]
            cm.__enter__.return_value = cm
            with patch("urllib.request.urlopen", return_value=cm):
                # need read to return chunks then empty
                resp = MagicMock()
                resp.read.side_effect = [data, b""]
                cm2 = MagicMock()
                cm2.__enter__.return_value = resp
                with patch("urllib.request.urlopen", return_value=cm2):
                    res = V.download_asset(asset, dest, None)
            self.assertEqual(res["status"], "downloaded")
            self.assertTrue(dest.exists())
            self.assertEqual(dest.read_bytes(), data)

    def test_download_bad_sha_not_saved(self):
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t) / "f"
            data = b"hello"
            wrong_sha = "0" * 64
            asset = self._asset(data, wrong_sha, len(data))
            resp = MagicMock()
            resp.read.side_effect = [data, b""]
            cm = MagicMock()
            cm.__enter__.return_value = resp
            with patch("urllib.request.urlopen", return_value=cm):
                res = V.download_asset(asset, dest, None)
            self.assertEqual(res["status"], "failed_verify")
            self.assertFalse(dest.exists())

    def test_no_overwrite_existing_valid(self):
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t) / "f"
            data = b"hello"
            dest.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            asset = self._asset(data, sha, len(data))
            # even if download attempted, should skip
            res = V.download_asset(asset, dest, None)
            self.assertEqual(res["status"], "skipped_valid")


class TestFetchReleasesMock(unittest.TestCase):
    def test_fetch_releases_paginates(self):
        page1 = [{"tag_name": f"r{i}"} for i in range(100)]
        page2 = [{"tag_name": "last"}]
        responses = [page1, page2]
        idx = {"i": 0}
        def fake_urlopen(req, timeout=60):
            cm = MagicMock()
            data = responses[idx["i"]]
            idx["i"] += 1
            cm.__enter__.return_value.read.return_value = json.dumps(data).encode()
            return cm
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rels = V.fetch_releases("o", "r", None)
        self.assertEqual(len(rels), 101)


if __name__ == "__main__":
    unittest.main()
