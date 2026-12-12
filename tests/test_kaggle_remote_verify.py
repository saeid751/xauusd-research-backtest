import io
import json
import unittest
import zipfile

from scripts.kaggle_remote_verify import (
    VerificationError,
    decode_manifest,
    resolve_remote_name,
)


class KaggleRemoteVerifyTests(unittest.TestCase):
    def test_resolves_prefixed_name(self):
        self.assertEqual(
            resolve_remote_name("a.csv", "xauusd_all", {"xauusd_all/a.csv": 3}),
            "xauusd_all/a.csv",
        )

    def test_resolves_kaggle_flattened_name(self):
        self.assertEqual(
            resolve_remote_name("a.csv", "xauusd_all", {"a.csv": 3}),
            "a.csv",
        )

    def test_resolves_tar_gz_bin_suffix(self):
        self.assertEqual(
            resolve_remote_name("a.tar.gz", "xauusd_all", {"a.tar.gz.bin": 7}),
            "a.tar.gz.bin",
        )

    def test_missing_name_returns_none(self):
        self.assertIsNone(resolve_remote_name("missing.csv", "xauusd_all", {}))

    def test_ambiguous_remote_name_fails_closed(self):
        with self.assertRaisesRegex(VerificationError, "Ambiguous"):
            resolve_remote_name(
                "a.csv", "xauusd_all",
                {"xauusd_all/a.csv": 3, "a.csv": 3},
            )

    def test_decodes_plain_manifest(self):
        raw = json.dumps({"files": [{"name": "a.csv"}]}).encode()
        self.assertEqual(decode_manifest(raw)["files"][0]["name"], "a.csv")

    def test_decodes_zip_wrapped_manifest(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("TRANSFER_MANIFEST.json", json.dumps({"files": []}))
        self.assertEqual(decode_manifest(stream.getvalue())["files"], [])


if __name__ == "__main__":
    unittest.main()
