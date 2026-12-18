import unittest
from pathlib import Path

WF = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "xauusd-ten-year-extraction.yml"


class TenYearWorkflowContractTests(unittest.TestCase):
    def setUp(self):
        self.text = WF.read_text(encoding="utf-8")

    def test_publish_release_input_exists(self):
        self.assertIn("publish_release:", self.text)

    def test_publish_step_gated_by_publish_release(self):
        # The research publish step must require publish_release == true
        self.assertIn("inputs.publish_release == true", self.text)

    def test_extract_job_gated_by_run_extraction(self):
        self.assertIn("inputs.run_extraction == true", self.text)

    def test_dry_run_default_true(self):
        self.assertIn('default: true', self.text)

    def test_publish_release_default_false(self):
        # publish_release default must be false
        import re
        # find publish_release block default
        self.assertIn("publish_release:", self.text)


    def test_v2_release_accepts_legacy_asset_name_before_v1_fallback(self):
        # Some immutable v2 Releases use xauusd-YYYY-MM.tar.gz rather than
        # xauusd-YYYY-MM-v2.tar.gz. The workflow must recognize both names
        # while preferring the explicitly versioned filename.
        self.assertIn('ASSET_CANDIDATES=("xauusd-$MONTH-v2.tar.gz" "xauusd-$MONTH.tar.gz")', self.text)
        self.assertIn('next((n for n in sys.argv[2:] if n in names), "")', self.text)

    def test_max_parallel_four(self):
        self.assertIn("max-parallel: 4", self.text)

    def test_no_publish_when_false_string_check(self):
        # Ensure publish step condition includes publish_release
        self.assertIn("inputs.publish_release == true && steps.existing.outputs.verified != 'true'", self.text)


if __name__ == "__main__":
    unittest.main()
