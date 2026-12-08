import json
import unittest
from pathlib import Path


class January2025StatusTests(unittest.TestCase):
    def test_january_2025_git_samples_remain_explicitly_invalid(self):
        path = Path(__file__).resolve().parents[1] / "data/xauusd/2025/01/STATUS.json"
        status = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(status["status"], "INVALID_SAMPLE_DO_NOT_USE")
        self.assertFalse(status["download_or_replacement_performed"])
        self.assertEqual(status["observed"]["bid"]["bytes"], 977)
        self.assertEqual(status["observed"]["ask"]["bytes"], 977)
        self.assertEqual(status["observed"]["bid"]["data_rows"], 20)
        self.assertEqual(status["observed"]["ask"]["data_rows"], 20)
        self.assertEqual(
            status["observed"]["bid"]["git_blob_sha"],
            status["observed"]["ask"]["git_blob_sha"],
        )


if __name__ == "__main__":
    unittest.main()
