import unittest
from datetime import date

from scripts.build_us_high_impact_event_calendar import (
    derive_related_fomc_events,
    parse_fomc_statement_page,
)


class CurrentFomcCalendarExtensionTests(unittest.TestCase):
    def test_2011_sep_meeting_derives_separate_sep_and_press_events(self):
        rows = derive_related_fomc_events(
            date(2011, 11, 2),
            "<p>Summary of Economic Projections</p>",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2011.htm",
        )
        self.assertEqual([x["event_type"] for x in rows],
                         ["FOMC_SEP", "FOMC_PRESS_CONFERENCE"])
        self.assertTrue(rows[0]["timestamp_et"].startswith("2011-11-02T14:00:00"))
        self.assertTrue(rows[1]["timestamp_et"].startswith("2011-11-02T14:30:00"))

    def test_first_2011_press_briefing_special_time_is_preserved(self):
        rows = derive_related_fomc_events(
            date(2011, 4, 27),
            "<p>FOMC meeting statement</p>",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2011.htm",
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["time_status"], "INFERRED_FED_2011_2012_SEP_TIME")
        self.assertTrue(rows[0]["timestamp_et"].startswith("2011-04-27T14:15:00"))
        self.assertTrue(rows[1]["timestamp_et"].startswith("2011-04-27T14:15:00"))

    def test_post_2018_meeting_derives_press_conference_without_sep_text(self):
        rows = derive_related_fomc_events(
            date(2018, 6, 13),
            "<p>FOMC meeting minutes</p>",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2018.htm",
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["event_type"], "FOMC_PRESS_CONFERENCE")
        self.assertEqual(rows[0]["time_status"],
                         "INFERRED_FED_POST_MARCH_2018_PRESS_CONFERENCE_TIME")
        self.assertTrue(rows[0]["timestamp_et"].startswith("2018-06-13T14:30:00"))

    def test_supplemental_statement_explicit_release_time(self):
        row, reason = parse_fomc_statement_page(
            "<p>For release at 8:30 a.m.</p>",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm",
            date(2020, 3, 3),
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "EXPLICIT_FED_PRESS_RELEASE")
        self.assertTrue(row["timestamp_et"].startswith("2020-03-03T08:30:00"))

    def test_supplemental_statement_fallback_requires_provenance(self):
        row, reason = parse_fomc_statement_page(
            "<p>Emergency FOMC statement</p>",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20080122b.htm",
            date(2008, 1, 22),
            fallback_clock=("8:30", "am"),
            fallback_time_source_url="https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf",
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "EXPLICIT_FED_MINUTES_REFERENCE")
        self.assertEqual(row["time_source_url"],
                         "https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf")

    def test_supplemental_statement_without_time_is_unresolved(self):
        row, reason = parse_fomc_statement_page(
            "<p>Emergency FOMC statement</p>",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm",
            date(2020, 3, 3),
        )
        self.assertIsNone(row)
        self.assertEqual(reason, "NO_EXPLICIT_RELEASE_TIME")


if __name__ == "__main__":
    unittest.main()
