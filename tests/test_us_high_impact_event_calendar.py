import unittest
from datetime import date
from zoneinfo import ZoneInfo

from scripts.build_us_high_impact_event_calendar import (
    extract_minutes_urls,
    extract_press_conference_urls,
    parse_bls_schedule,
    parse_fomc_minutes,
    parse_fomc_press_conference,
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
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_MARCH_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2003-01-29T14:15:00"))
        self.assertIn("questions-and-answers-the-information-content", row["time_source_url"])

    def test_2008_sep_meeting_statement_remains_215(self):
        html = "<p>Summary of Economic Projections. FOMC minutes.</p>"
        row, reason = parse_fomc_minutes(
            html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20081029.htm"
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_MARCH_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2008-10-29T14:15:00"))

    def test_2011_sep_statement_and_press_conference_are_separate_events(self):
        minutes_html = "<p>Summary of Economic Projections. Minutes of the November 1-2, 2011 meeting.</p>"
        statement, reason = parse_fomc_minutes(
            minutes_html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20111102.htm"
        )
        self.assertIsNone(reason)
        press_html = """
        <p>Related Information</p>
        <p>FOMC Meeting Statement (Released November 2, 2011 at 12:30 p.m.)</p>
        <p>Projections Materials: PDF (Released November 2, 2011 at 2:15 p.m.)</p>
        """
        press, reason = parse_fomc_press_conference(
            press_html,
            "https://www.federalreserve.gov/monetarypolicy/fomcpresconf20111102.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2011.htm",
        )
        self.assertIsNone(reason)
        self.assertEqual(statement["event_type"], "FOMC_STATEMENT")
        self.assertEqual(press["event_type"], "FOMC_PRESS_CONFERENCE")
        self.assertTrue(statement["timestamp_et"].startswith("2011-11-02T12:30:00"))
        self.assertTrue(press["timestamp_et"].startswith("2011-11-02T14:30:00"))
        self.assertNotEqual(statement["timestamp_utc"], press["timestamp_utc"])

    def test_first_2011_press_briefing_uses_215_materials_release_time(self):
        html = """
        <p>FOMC: Press Conference on April 27, 2011</p>
        <p>FOMC Meeting Statement (Released April 27, 2011 at 12:30 p.m.)</p>
        <p>Projections Materials: PDF (Released April 27, 2011 at 2:15 p.m.)</p>
        """
        row, reason = parse_fomc_press_conference(
            html,
            "https://www.federalreserve.gov/monetarypolicy/fomcpresconf20110427.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2011.htm",
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_FIRST_PRESS_CONFERENCE_2011")
        self.assertTrue(row["timestamp_et"].startswith("2011-04-27T14:15:00"))
        self.assertTrue(row["timestamp_utc"].startswith("2011-04-27T18:15:00"))

    def test_2018_press_conferences_are_extracted_as_separate_meeting_events(self):
        html = "".join(
            f'<a href="/monetarypolicy/fomcpresconf{d}.htm">Press Conference</a>'
            for d in ("20180321", "20180613", "20180926", "20181219")
        )
        rows = extract_press_conference_urls(
            html, "https://www.federalreserve.gov/monetarypolicy/fomchistorical2018.htm"
        )
        self.assertEqual([x["meeting_date"].isoformat() for x in rows],
                         ["2018-03-21", "2018-06-13", "2018-09-26", "2018-12-19"])

    def test_2021_calendar_links_press_conference_for_each_regular_meeting(self):
        dates = ("20210127", "20210317", "20210428", "20210616",
                 "20210728", "20210922", "20211103", "20211215")
        html = "".join(
            f'<a href="/monetarypolicy/fomcpresconf{d}.htm">Press Conference</a>'
            for d in dates
        )
        rows = extract_press_conference_urls(
            html, "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
        )
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0]["meeting_date"], date(2021, 1, 27))
        self.assertEqual(rows[-1]["meeting_date"], date(2021, 12, 15))

    def test_2018_projection_materials_at_200_does_not_move_press_conference_from_230(self):
        html = """
        <p>FOMC Meeting Statement (Released March 21, 2018 at 2:00 p.m.)</p>
        <p>Projections Materials: PDF (Released March 21, 2018 at 2:00 p.m.)</p>
        <p>Press Conference Transcript</p>
        """
        row, reason = parse_fomc_press_conference(
            html,
            "https://www.federalreserve.gov/monetarypolicy/fomcpresconf20180321.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2018.htm",
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRESS_CONFERENCE_REGIME")
        self.assertTrue(row["timestamp_et"].startswith("2018-03-21T14:30:00"))

    def test_post_2013_press_conference_time_is_230(self):
        html = "<p>Press Conference transcript</p>"
        row, reason = parse_fomc_press_conference(
            html,
            "https://www.federalreserve.gov/monetarypolicy/fomcpresconf20180321.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomchistorical2018.htm",
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRESS_CONFERENCE_REGIME")
        self.assertTrue(row["timestamp_et"].startswith("2018-03-21T14:30:00"))

    def test_fomc_post_2013_time_regime_is_flagged(self):
        html = "<html><body><p>Minutes of the January 29-30, 2013 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20130320.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_POST_MARCH_2013_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2013-03-20T14:00:00"))


if __name__ == "__main__":
    unittest.main()
