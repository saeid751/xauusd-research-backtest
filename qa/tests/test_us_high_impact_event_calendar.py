import unittest
from datetime import date
from zoneinfo import ZoneInfo

from scripts.build_us_high_impact_event_calendar import (
    extract_minutes_urls,
    parse_bls_schedule,
    parse_fomc_minutes,
)


class EventCalendarParserTests(unittest.TestCase):
    def test_old_bls_schedule_format_and_year_rollover(self):
        html = """
        <html><body><pre>
        The Employment Situation, December 2002       Jan. 10       8:30 am
        Consumer Price Index, December 2002           Jan. 16       8:30 am
        The Employment Situation, November 2003       Dec.  5       8:30 am
        </pre></body></html>
        """
        rows = parse_bls_schedule(2003, html, "https://www.bls.gov/schedule/2003/home.htm")
        self.assertEqual([x["event_type"] for x in rows], ["NFP", "CPI", "NFP"])
        self.assertTrue(rows[0]["timestamp_et"].startswith("2003-01-10T08:30:00"))
        self.assertTrue(rows[2]["timestamp_et"].startswith("2003-12-05T08:30:00"))

    def test_new_bls_table_format_and_dst_conversion(self):
        html = """
        <table><tr><td>Friday, January 9, 2026</td><td>08:30 AM</td>
        <td>Employment Situation for December 2025</td></tr>
        <tr><td>Tuesday, June 16, 2026</td><td>08:30 AM</td>
        <td>Consumer Price Index for May 2026</td></tr></table>
        """
        rows = parse_bls_schedule(2026, html, "https://www.bls.gov/schedule/2026/home.htm")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["timestamp_utc"], "2026-01-09T13:30:00+00:00")
        self.assertEqual(rows[1]["timestamp_utc"], "2026-06-16T12:30:00+00:00")

    def test_extracts_legacy_and_current_fomc_minutes_urls(self):
        html = """
        <a href="/fomc/minutes/20030129.htm">Minutes</a>
        <a href="/monetarypolicy/fomcminutes20261209.htm">HTML</a>
        """
        urls = extract_minutes_urls(html, "https://www.federalreserve.gov/monetarypolicy/fomchistorical2003.htm")
        self.assertIn("https://www.federalreserve.gov/fomc/minutes/20030129.htm", urls)
        self.assertIn("https://www.federalreserve.gov/monetarypolicy/fomcminutes20261209.htm", urls)

    def test_fomc_explicit_release_time(self):
        html = """
        <html><body><p>The vote encompassed approval of the statement below
        to be released at 2:15 p.m.</p></body></html>
        """
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/fomc/minutes/20030129.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "EXPLICIT_MINUTES_RELEASE_TIME")
        self.assertTrue(row["timestamp_et"].startswith("2003-01-29T14:15:00"))

    def test_fomc_inferred_legacy_time_is_flagged(self):
        html = "<html><body><p>Minutes of the January 28-29, 2003 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/fomc/minutes/20030129.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2003-01-29T14:15:00"))
        self.assertIn("2025048pap.pdf", row["time_source_url"])

    def test_fomc_post_2013_time_regime_is_flagged(self):
        html = "<html><body><p>Minutes of the January 29-30, 2013 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20130130.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2013-01-30T14:15:00"))

    def test_fomc_march_2013_time_regime_change_is_applied_on_march_20(self):
        html = "<html><body><p>Minutes of the March 19-20, 2013 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20130320.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_POST_MARCH_2013_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2013-03-20T14:00:00"))


if __name__ == "__main__":
    unittest.main()
