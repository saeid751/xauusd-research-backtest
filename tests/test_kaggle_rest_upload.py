import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from scripts.kaggle_rest_upload import (
    KaggleRestClient,
    build_transfer_manifest,
    inventory_flat_directory,
)


class FakeResponse:
    def __init__(self, status=200, payload=None, content=b"", headers=None):
        self.status_code = status
        self._payload = payload or {}
        self.content = content
        self.headers = headers or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class KaggleRestUploadTests(unittest.TestCase):
    def test_inventory_hashes_all_files_and_rejects_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "xauusd_all"
            root.mkdir()
            (root / "a.csv").write_bytes(b"abc")
            rows = inventory_flat_directory(root)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["sha256"], hashlib.sha256(b"abc").hexdigest())
            (root / "empty.csv").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "zero-byte"):
                inventory_flat_directory(root)

    def test_inventory_rejects_nested_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "xauusd_all"
            root.mkdir()
            (root / "a.csv").write_bytes(b"abc")
            (root / "nested").mkdir()
            with self.assertRaisesRegex(ValueError, "must be flat"):
                inventory_flat_directory(root)

    def test_manifest_contains_hashes_and_flat_names(self):
        rows = [{"name": "a.csv", "size": 3, "sha256": "abc", "path": "/tmp/a.csv"}]
        raw = build_transfer_manifest(rows, "owner/dataset", "xauusd_all")
        payload = json.loads(raw)
        self.assertEqual(payload["files"][0]["name"], "a.csv")
        self.assertEqual(payload["files"][0]["size"], 3)
        self.assertEqual(payload["remote_prefix"], "xauusd_all")

    def test_start_blob_upload_uses_current_sdk_contract(self):
        session = Mock()
        session.headers = {}
        session.post.return_value = FakeResponse(payload={"token": "blob-token", "createUrl": "https://upload.invalid"})
        client = KaggleRestClient("user", "KGAT_test", session=session, storage_session=Mock())
        token, url = client.start_blob_upload("xauusd_all/a.csv", 3, 123)
        self.assertEqual(token, "blob-token")
        self.assertEqual(url, "https://upload.invalid")
        args, kwargs = session.post.call_args
        self.assertEqual(args[0], "https://api.kaggle.com/v1/blobs.BlobApiService/StartBlobUpload")
        self.assertEqual(kwargs["json"], {
            "type": "DATASET",
            "name": "xauusd_all/a.csv",
            "contentLength": 3,
            "lastModifiedEpochSeconds": 123,
        })

    def test_create_dataset_version_does_not_delete_old_versions(self):
        session = Mock()
        session.headers = {}
        session.post.return_value = FakeResponse(payload={"status": "ok"})
        client = KaggleRestClient("user", "KGAT_test", session=session, storage_session=Mock())
        client.create_dataset_version("owner/dataset", "verified archive", ["t1", "t2"])
        args, kwargs = session.post.call_args
        self.assertEqual(args[0], "https://api.kaggle.com/v1/datasets.DatasetApiService/CreateDatasetVersion")
        self.assertFalse(kwargs["json"]["body"]["deleteOldVersions"])
        self.assertEqual(kwargs["json"]["body"]["files"], [{"token": "t1"}, {"token": "t2"}])

    def test_resumable_upload_uses_confirmed_offset(self):
        import tempfile
        storage = Mock()
        storage.put.side_effect = [
            FakeResponse(status=308, headers={"Range": "bytes=0-3"}),
            FakeResponse(status=308, headers={"Range": "bytes=0-3"}),
            FakeResponse(status=201),
        ]
        client = KaggleRestClient("user", "KGAT_test", session=Mock(), storage_session=storage)
        with tempfile.NamedTemporaryFile() as tmp:
            tmp.write(b"0123456789")
            tmp.flush()
            client._put_file_resumable(Path(tmp.name), "https://upload.invalid")
        self.assertEqual(storage.put.call_count, 3)
        resume_headers = storage.put.call_args_list[2].kwargs["headers"]
        self.assertEqual(resume_headers["Content-Length"], "6")
        self.assertEqual(resume_headers["Content-Range"], "bytes 4-9/10")

    def test_download_accepts_raw_small_file_not_only_zip(self):
        session = Mock()
        session.headers = {}
        session.get.return_value = FakeResponse(content=b"a,b\n1,2\n")
        client = KaggleRestClient("user", "KGAT_test", session=session, storage_session=Mock())
        result = client.download_file_bytes("owner/dataset", "xauusd_all/a.csv")
        self.assertEqual(result, b"a,b\n1,2\n")

    def test_download_unwraps_single_member_zip_for_large_file_route(self):
        import io
        import zipfile
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("a.csv", b"a,b\n1,2\n")
        session = Mock()
        session.headers = {}
        session.get.return_value = FakeResponse(content=stream.getvalue())
        client = KaggleRestClient("user", "KGAT_test", session=session, storage_session=Mock())
        self.assertEqual(client.download_file_bytes("owner/dataset", "xauusd_all/a.csv"), b"a,b\n1,2\n")


if __name__ == "__main__":
    unittest.main()
