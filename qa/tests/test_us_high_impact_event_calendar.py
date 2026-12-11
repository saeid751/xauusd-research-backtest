import unittest
from datetime import date
from zoneinfo import ZoneInfo

from scripts.build_us_high_impact_event_calendar import (
    extract_minutes_urls,
    parse_bls_schedule,
    parse_fomc_minutes,
    parse_fomc_statement_page,
    validate_bls_month_coverage,
    apply_bls_release_overrides,
    visible_text,
    derive_related_fomc_events,
)


class EventCalendarParserTests(unittest.TestCase):
    def test_bls_reference_period_coverage_allows_documented_cancellation(self):
        records = [
            {"event_type": "NFP", "reference_period": "2003-04"},
            {"event_type": "NFP", "reference_period": "2003-06"},
            {"event_type": "CPI", "reference_period": "2003-04"},
            {"event_type": "CPI", "reference_period": "2003-05"},
            {"event_type": "CPI", "reference_period": "2003-06"},
        ]
        result = validate_bls_month_coverage(
            records, date(2003, 5, 1), date(2003, 7, 31),
            documented_cancellations={("NFP", "2003-05")},
        )
        self.assertEqual(result["expected_reference_months"], ["2003-04", "2003-05", "2003-06"])
        self.assertEqual(result["by_type"]["NFP"]["documented_cancelled_reference_months"], ["2003-05"])
        self.assertEqual(result["by_type"]["NFP"]["unexplained_missing_reference_months"], [])
        self.assertEqual(result["by_type"]["CPI"]["unexplained_missing_reference_months"], [])

    def test_bls_revised_dates_replace_mirror_schedule_and_drop_cancelled_releases(self):
        rows = [
            {"event_type": "NFP", "reference_period": "2025-10", "source_family": "BLS_annual_release_schedule"},
            {"event_type": "CPI", "reference_period": "2025-10", "source_family": "BLS_annual_release_schedule"},
            {"event_type": "CPI", "reference_period": "2025-11", "source_family": "BLS_annual_release_schedule"},
            {"event_type": "NFP", "reference_period": "2026-01", "source_family": "BLS_annual_release_schedule"},
            {"event_type": "CPI", "reference_period": "2026-01", "source_family": "BLS_annual_release_schedule"},
        ]
        out = apply_bls_release_overrides(rows, "test-source-sha256")
        by_key = {(x["event_type"], x["reference_period"]): x for x in out}
        self.assertNotIn(("NFP", "2025-10"), by_key)
        self.assertNotIn(("CPI", "2025-10"), by_key)
        self.assertEqual(by_key[("CPI", "2025-11")]["timestamp_utc"], "2025-12-18T13:30:00+00:00")
        self.assertEqual(by_key[("NFP", "2026-01")]["timestamp_utc"], "2026-02-11T13:30:00+00:00")
        self.assertEqual(by_key[("CPI", "2026-01")]["timestamp_utc"], "2026-02-13T13:30:00+00:00")
        self.assertTrue(all(x["source_sha256"] == "test-source-sha256" for x in out))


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
        self.assertEqual(rows[0]["reference_period"], "2002-12")
        self.assertTrue(rows[2]["timestamp_et"].startswith("2003-12-05T08:30:00"))
        self.assertEqual(rows[2]["reference_period"], "2003-11")

    def test_december_reference_period_rolls_legacy_release_into_next_year(self):
        html = """
        <html><body><pre>
        Consumer Price Index, December 2004       Jan. 19       8:30 am
        </pre></body></html>
        """
        rows = parse_bls_schedule(2004, html, "https://www.bls.gov/schedule/2004/home.htm")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["reference_period"], "2004-12")
        self.assertTrue(rows[0]["timestamp_et"].startswith("2005-01-19T08:30:00"))

    def test_visible_text_keeps_bls_table_cells_on_one_row(self):
        html = "<table><tr><td>Friday, January 9, 2026</td><td>08:30 AM</td>\n<td>Employment Situation for December 2025</td></tr></table>"
        lines = [line.strip() for line in visible_text(html).splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        normalized = " ".join(lines[0].split())
        self.assertIn("January 9, 2026 08:30 AM Employment Situation", normalized)

    def test_new_bls_table_format_and_dst_conversion(self):
        html = """
        <table><tr><td>Friday, January 9, 2026</td><td>08:30 AM</td>
        <td>Employment Situation for December 2025</td></tr>
        <tr><td>Tuesday, June 16, 2026</td><td>08:30 AM</td>
        <td>Consumer Price Index for May 2026</td></tr>
        <tr><td>Thursday, March 20, 2008</td><td>10:00 AM</td>
        <td>Employment Situation of Veterans for August 2007</td></tr></table>
        """
        rows = parse_bls_schedule(2026, html, "https://www.bls.gov/schedule/2026/home.htm")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["timestamp_utc"], "2026-01-09T13:30:00+00:00")
        self.assertEqual(rows[0]["reference_period"], "2025-12")
        self.assertEqual(rows[1]["timestamp_utc"], "2026-06-16T12:30:00+00:00")
        self.assertEqual(rows[1]["reference_period"], "2026-05")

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

    def test_supplemental_emergency_fomc_statements_use_explicit_times(self):
        cases = [
            ("2008-10-08", "For release at 7:00 a.m. EDT", "2008-10-08T07:00:00"),
            ("2020-03-03", "For release at 10:00 a.m. EST", "2020-03-03T10:00:00"),
            ("2020-03-15", "For release at 5:00 p.m. EDT", "2020-03-15T17:00:00"),
            ("2020-03-23", "For release at 8:00 a.m. EDT", "2020-03-23T08:00:00"),
        ]
        for day, text, expected in cases:
            html = f"<html><body><p>{text}</p></body></html>"
            row, reason = parse_fomc_statement_page(
                html, "https://www.federalreserve.gov/newsevents/pressreleases/test.htm",
                date.fromisoformat(day),
            )
            self.assertIsNone(reason)
            self.assertEqual(row["time_status"], "EXPLICIT_FED_PRESS_RELEASE")
            self.assertTrue(row["timestamp_et"].startswith(expected))

    def test_2008_january_emergency_statement_uses_minutes_time_reference(self):
        html = "<html><body><p>For immediate release</p></body></html>"
        row, reason = parse_fomc_statement_page(
            html, "https://www.federalreserve.gov/newsevents/pressreleases/monetary20080122b.htm",
            date(2008, 1, 22), fallback_clock=("8:30", "am"),
            fallback_time_source_url="https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf",
        )
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "EXPLICIT_FED_MINUTES_REFERENCE")
        self.assertTrue(row["timestamp_et"].startswith("2008-01-22T08:30:00"))

    def test_2008_sep_meeting_statement_remains_215(self):
        html = "<html><body><p>Summary of Economic Projections. Minutes of the September 16, 2008 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20080916.htm")
        self.assertIsNone(reason)
        self.assertTrue(row["timestamp_et"].startswith("2008-09-16T14:15:00"))

    def test_2011_sep_statement_and_press_conference_are_separate_events(self):
        html = "<html><body><p>Summary of Economic Projections. Statement to be released at 12:30 p.m.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20111102.htm")
        self.assertIsNone(reason)
        self.assertTrue(row["timestamp_et"].startswith("2011-11-02T12:30:00"))
        related = derive_related_fomc_events(date(2011, 11, 2), html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20111102.htm")
        self.assertEqual([x["event_type"] for x in related], ["FOMC_SEP", "FOMC_PRESS_CONFERENCE"])
        self.assertTrue(related[0]["timestamp_et"].startswith("2011-11-02T14:00:00"))
        self.assertTrue(related[1]["timestamp_et"].startswith("2011-11-02T14:30:00"))

    def test_first_2011_press_briefing_timing_is_special(self):
        html = "<html><body><p>Summary of Economic Projections.</p></body></html>"
        related = derive_related_fomc_events(date(2011, 4, 27), html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20110427.htm")
        self.assertTrue(related[0]["timestamp_et"].startswith("2011-04-27T14:15:00"))
        self.assertTrue(related[1]["timestamp_et"].startswith("2011-04-27T14:15:00"))

    def test_2018_press_conferences_follow_every_meeting(self):
        html = "<html><body><p>Minutes without SEP.</p></body></html>"
        related = derive_related_fomc_events(date(2018, 3, 21), html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20180321.htm")
        self.assertEqual(len(related), 1)
        self.assertEqual(related[0]["event_type"], "FOMC_PRESS_CONFERENCE")
        self.assertTrue(related[0]["timestamp_et"].startswith("2018-03-21T14:30:00"))

    def test_fomc_inferred_legacy_time_is_flagged(self):
        html = "<html><body><p>Minutes of the January 28-29, 2003 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/fomc/minutes/20030129.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_MARCH_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2003-01-29T14:15:00"))
        self.assertIn("questions-and-answers-the-information-content", row["time_source_url"])

    def test_january_2013_meeting_uses_215(self):
        html = "<html><body><p>Minutes of the January 29-30, 2013 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20130130.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_PRE_MARCH_2013_TYPICAL_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2013-01-30T14:15:00"))

    def test_march_2013_meeting_uses_200(self):
        html = "<html><body><p>Minutes of the March 19-20, 2013 FOMC meeting.</p></body></html>"
        row, reason = parse_fomc_minutes(html, "https://www.federalreserve.gov/monetarypolicy/fomcminutes20130320.htm")
        self.assertIsNone(reason)
        self.assertEqual(row["time_status"], "INFERRED_FED_POST_MARCH_2013_PATTERN")
        self.assertTrue(row["timestamp_et"].startswith("2013-03-20T14:00:00"))


if __name__ == "__main__":
    unittest.main()
