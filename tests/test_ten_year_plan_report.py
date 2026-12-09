import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "reports" / "execution" / "xauusd_ten_year_plan.json"


class TenYearPlanReportTests(unittest.TestCase):
    def test_file_exists_and_120_months(self):
        self.assertTrue(PLAN.exists(), "plan report missing")
        data = json.loads(PLAN.read_text(encoding="utf-8"))
        self.assertEqual(data["range"]["months"], 120)
        self.assertEqual(len(data["months"]), 120)

    def test_unique_months(self):
        data = json.loads(PLAN.read_text(encoding="utf-8"))
        labels = [m["label"] for m in data["months"]]
        self.assertEqual(len(labels), len(set(labels)))
        self.assertEqual(labels[0], "2016-12")
        self.assertEqual(labels[-1], "2026-11")

    def test_each_month_has_required_fields(self):
        data = json.loads(PLAN.read_text(encoding="utf-8"))
        required = {"label", "from_utc", "to_utc_exclusive", "release_status",
                    "asset_type", "validation_status", "required_action"}
        for m in data["months"]:
            self.assertTrue(required.issubset(m.keys()), m.get("label"))


if __name__ == "__main__":
    unittest.main()
