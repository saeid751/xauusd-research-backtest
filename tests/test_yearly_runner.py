import unittest
from datetime import date
from scripts.run_xauusd_yearly_month import raw_release_candidates, month_bounds

class YearlyRunnerTests(unittest.TestCase):
    def test_v2_is_preferred_to_v1_for_existing_raw_months(self):
        self.assertEqual(raw_release_candidates("2026-05"), [
            "xauusd-data-2026-05-2026-05-01-2026-06-01-v2",
            "xauusd-data-2026-05-2026-05-01-2026-06-01-v1",
        ])
    def test_year_window_has_twelve_calendar_months(self):
        months=[]; current=date(2025,12,1); end=date(2026,12,1)
        while current<end:
            months.append(current.strftime("%Y-%m"))
            current=date(current.year+(current.month==12),1 if current.month==12 else current.month+1,1)
        self.assertEqual(len(months),12)
        self.assertEqual(months[0],"2025-12")
        self.assertEqual(months[-1],"2026-11")
    def test_month_bounds(self):
        self.assertEqual(tuple(str(x) for x in month_bounds("2025-12")),("2025-12-01","2026-01-01"))
    def test_raw_v2_asset_candidates_support_both_published_names(self):
        from scripts.run_xauusd_yearly_month import raw_asset_candidates
        self.assertEqual(raw_asset_candidates("2026-05","xauusd-data-2026-05-2026-05-01-2026-06-01-v2"),
                         ["xauusd-2026-05-v2.tar.gz","xauusd-2026-05.tar.gz"])
        self.assertEqual(raw_asset_candidates("2026-03","xauusd-data-2026-03-2026-03-01-2026-04-01-v1"),
                         ["xauusd-2026-03.tar.gz"])

if __name__=="__main__": unittest.main()
