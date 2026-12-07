import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "download_xauusd.py"
SPEC = importlib.util.spec_from_file_location("xauusd_pipeline_contract", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class PipelineContractTests(unittest.TestCase):
    def test_long_archive_gap_is_never_hidden_as_expected_closure(self):
        import pandas as pd
        index = pd.DatetimeIndex([
            pd.Timestamp("2003-10-31T21:00:00Z"),
            pd.Timestamp("2025-01-01T00:00:00Z"),
        ])
        self.assertEqual(module.gap_report(index)["unexpected_runs"], 1)


if __name__ == "__main__":
    unittest.main()
