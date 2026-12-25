import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_gap_classification.py"
SPEC = importlib.util.spec_from_file_location("validate_gap_classification", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class GapClassificationValidationTests(unittest.TestCase):
    def test_multi_year_weekend_holiday_is_caught(self):
        gaps = [{"from_utc": "2012-04-02T23:54:00+00:00", "to_utc": "2015-01-19T02:00:00+00:00", "gap_hours": 24506.1, "classification": "WEEKEND_HOLIDAY"}]
        errors = []
        for g in gaps:
            errors.extend(mod.validate_gap_entry(g))
        self.assertTrue(len(errors) > 0)
        self.assertIn("misclassified", errors[0])

    def test_normal_weekend_passes(self):
        gaps = [{"from_utc": "2012-03-23T23:54:00+00:00", "to_utc": "2012-03-26T01:05:00+00:00", "gap_hours": 50.0, "classification": "WEEKEND_HOLIDAY"}]
        errors = []
        for g in gaps:
            errors.extend(mod.validate_gap_entry(g))
        self.assertEqual(errors, [])

    def test_multi_day_gap_over_30_days_caught(self):
        gaps = [{"from_utc": "2012-04-02T23:54:00+00:00", "to_utc": "2015-01-19T02:00:00+00:00", "gap_hours": 24506.1, "classification": "HOLIDAY"}]
        errors = []
        for g in gaps:
            errors.extend(mod.validate_gap_entry(g))
        self.assertTrue(len(errors) > 0)

    def test_validate_gap_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gaps.json"
            data = [{"from_utc": "2012-04-02T23:54:00+00:00", "to_utc": "2015-01-19T02:00:00+00:00", "gap_hours": 24506.1, "classification": "WEEKEND_HOLIDAY"}]
            path.write_text(json.dumps(data), encoding="utf-8")
            errors = mod.validate_gap_file(path)
            self.assertTrue(len(errors) > 0)

    def test_validate_gap_file_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gaps.json"
            data = [{"from_utc": "2012-03-23T23:54:00+00:00", "to_utc": "2012-03-26T01:05:00+00:00", "gap_hours": 50.0, "classification": "WEEKEND_HOLIDAY"}]
            path.write_text(json.dumps(data), encoding="utf-8")
            errors = mod.validate_gap_file(path)
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
