#!/usr/bin/env python3
"""Build a source-linked US high-impact release calendar for XAUUSD research.

Sources:
- BLS annual major-indicator schedules (NFP / Employment Situation and CPI).
- Federal Reserve FOMC minutes, which record the statement's scheduled release time.

All event times are converted from America/New_York to UTC. The script records
unresolved FOMC pages instead of guessing a release time.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import requests

ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
BLS_YEAR_URL = "https://www.bls.gov/schedule/{year}/home.htm"
FED_YEAR_URL = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{year}.htm"
FED_CURRENT_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7,
    "july": 7, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12,
    "december": 12,
}
MONTH_PATTERN = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
OLD_DATE_TIME = re.compile(
    rf"(?P<month>{MONTH_PATTERN})\s+(?P<day>\d{{1,2}})(?:,\s*(?P<year>20\d{{2}}))?\s+"
    rf"(?P<hour>\d{{1,2}}:\d{{2}})\s*(?P<ampm>a\.?m\.?|p\.?m\.?)",
    re.I,
)
NEW_DATE_TIME = re.compile(
    rf"(?P<month>{MONTH_PATTERN})\s+(?P<day>\d{{1,2}}),\s*(?P<year>20\d{{2}})\s+"
    rf"(?P<hour>\d{{1,2}}:\d{{2}})\s*(?P<ampm>a\.?m\.?|p\.?m\.?)",
    re.I,
)
FOMC_MINUTES_HREF = re.compile(r"""href=["']([^"']*(?:fomcminutes\d{8}|/fomc/minutes/\d{8})\.htm(?:\?[^"']*)?)["']""", re.I)
FOMC_DATE = re.compile(r"(?:fomcminutes|/fomc/minutes/)(\d{8})\.htm", re.I)
FOMC_TIMING_RESEARCH_URL = "https://www.federalreserve.gov/econres/notes/feds-notes/questions-and-answers-the-information-content-of-the-post-fomc-meeting-press-conference-20211012.html"
FOMC_RELEASE_TIME = re.compile(
    r"statement.{0,180}?to be released at\s+(\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?))",
    re.I | re.S,
)


FOR_RELEASE_AT = re.compile(
    r"for release at\s+(\d{1,2}(?::\d{2})?)\s*(a\.?m\.?|p\.?m\.?)",
    re.I,
)
UNSCHEDULED_FOMC_STATEMENTS = [
    {
        "date": date(2008, 1, 22),
        "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20080122b.htm",
        "fallback_clock": ("8:30", "am"),
        "time_source_url": "https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf",
    },
    {"date": date(2008, 10, 8), "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20081008a.htm"},
    {"date": date(2020, 3, 3), "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm"},
    {"date": date(2020, 3, 15), "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a.htm"},
    {"date": date(2020, 3, 23), "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200323a.htm"},
]


class VisibleText(HTMLParser):
    BLOCKS = {"br", "p", "div", "pre", "tr", "li", "h1", "h2", "h3", "h4"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0
        self.in_table_row = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip_depth += 1
        if self.skip_depth:
            return
        if tag == "tr":
            self.parts.append("\n")
            self.in_table_row = True
        elif self.in_table_row and tag in ("td", "th", "br", "p", "div"):
            self.parts.append(" ")
        elif not self.in_table_row and tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip_depth:
            self.skip_depth -= 1
        if self.skip_depth:
            return
        if tag == "tr":
            self.parts.append("\n")
            self.in_table_row = False
        elif self.in_table_row and tag in ("td", "th", "br", "p", "div"):
            self.parts.append(" ")
        elif not self.in_table_row and tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.skip_depth:
            return
        if self.in_table_row:
            value = " ".join(data.split())
            if value:
                self.parts.append(value + " ")
        else:
            self.parts.append(data)

    def text(self):
        return "".join(self.parts)



def visible_text(html: str) -> str:
    parser = VisibleText()
    parser.feed(html)
    return parser.text()


def parse_clock(hour_text: str, ampm_text: str):
    normalized = ampm_text.lower().replace(".", "").replace(" ", "")
    return datetime.strptime(f"{hour_text} {normalized}", "%I:%M %p").time()


def event_timestamp(event_date: date, clock):
    local = datetime.combine(event_date, clock).replace(tzinfo=ET)
    return local, local.astimezone(UTC)


def classify_bls_line(line: str):
    lower = line.lower()
    if "employment situation" in lower:
        return "NFP"
    if "consumer price index" in lower:
        return "CPI"
    return None


def parse_bls_schedule(year: int, html: str, source_url: str):
    text = visible_text(html)
    records = []
    current_year = year
    previous_month = None
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        event_type = classify_bls_line(line)
        if not event_type:
            continue
        match = NEW_DATE_TIME.search(line) or OLD_DATE_TIME.search(line)
        if not match:
            continue
        month_name = match.group("month").lower().rstrip(".")
        month = MONTHS.get(month_name)
        if month is None:
            continue
        day = int(match.group("day"))
        explicit_year = match.group("year")
        if explicit_year:
            event_year = int(explicit_year)
        else:
            if previous_month is not None and previous_month >= 10 and month <= 2:
                current_year += 1
            event_year = current_year
        previous_month = month
        try:
            event_date = date(event_year, month, day)
            clock = parse_clock(match.group("hour"), match.group("ampm"))
        except ValueError:
            continue
        local, utc = event_timestamp(event_date, clock)
        records.append({
            "event_type": event_type,
            "event_name": "Employment Situation (NFP)" if event_type == "NFP" else "Consumer Price Index",
            "timestamp_et": local.isoformat(),
            "timestamp_utc": utc.isoformat(),
            "source_url": source_url,
            "time_source_url": source_url,
            "source_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
            "source_family": "BLS_annual_release_schedule",
            "time_status": "EXPLICIT_BLS_TIME",
        })
    return records


def extract_minutes_urls(html: str, page_url: str):
    return sorted({urljoin(page_url, match.group(1)) for match in FOMC_MINUTES_HREF.finditer(html)})


def parse_fomc_minutes(html: str, source_url: str):
    date_match = FOMC_DATE.search(source_url)
    if not date_match:
        return None, "NO_MEETING_DATE_IN_URL"
    meeting_date = datetime.strptime(date_match.group(1), "%Y%m%d").date()
    text = visible_text(html)
    match = FOMC_RELEASE_TIME.search(text)
    time_source_url = source_url
    if match:
        raw_clock = match.group(1).lower().replace(".", "").strip()
        clock_match = re.search(r"(\d{1,2}(?::\d{2})?)\s*(am|pm)", raw_clock)
        if not clock_match:
            return None, "UNPARSEABLE_STATEMENT_RELEASE_TIME"
        hour_text = clock_match.group(1)
        if ":" not in hour_text:
            hour_text += ":00"
        try:
            clock = parse_clock(hour_text, clock_match.group(2))
        except ValueError:
            return None, "INVALID_STATEMENT_RELEASE_TIME"
        time_status = "EXPLICIT_MINUTES_RELEASE_TIME"
    else:
        # The Fed's historical research documents the regime change:
        # pre-March-2013 statements were typically around 2:15 p.m.; from
        # March 2013 onward, statements were consistently at 2:00 p.m.
        # Before 2013, SEP-associated statements were often released at 12:30.
        lower = text.lower()
        has_sep = "summary of economic projections" in lower
        # The statement-time regimes are date-dependent:
        # - Before the 2011 press-briefing regime: usually 2:15 p.m.
        # - 2011-2012 SEP/press-conference meetings: 12:30 p.m. statement.
        # - From the March 2013 meeting: 2:00 p.m. statement.
        # SEP meetings in 2007-2010 still used the 2:15 p.m. statement time.
        if meeting_date >= date(2013, 3, 20):
            clock = datetime.strptime("2:00 pm", "%I:%M %p").time()
            time_status = "INFERRED_FED_POST_MARCH_2013_PATTERN"
        elif date(2011, 4, 27) <= meeting_date <= date(2012, 12, 31) and has_sep:
            clock = datetime.strptime("12:30 pm", "%I:%M %p").time()
            time_status = "INFERRED_FED_2011_2012_SEP_STATEMENT_PATTERN"
        else:
            clock = datetime.strptime("2:15 pm", "%I:%M %p").time()
            time_status = "INFERRED_FED_PRE_MARCH_2013_TYPICAL_PATTERN"
        time_source_url = FOMC_TIMING_RESEARCH_URL
    local, utc = event_timestamp(meeting_date, clock)
    return {
        "event_type": "FOMC_STATEMENT",
        "event_name": "FOMC policy statement",
        "timestamp_et": local.isoformat(),
        "timestamp_utc": utc.isoformat(),
        "source_url": source_url,
        "time_source_url": time_source_url,
        "source_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "source_family": "Federal_Reserve_FOMC_minutes",
        "time_status": time_status,
    }, None


def parse_fomc_statement_page(html: str, source_url: str, event_date: date,
                               fallback_clock=None, fallback_time_source_url=None):
    """Parse supplemental FOMC statement pages, including emergency announcements."""
    text = visible_text(html)
    match = FOR_RELEASE_AT.search(text)
    if match:
        clock = parse_clock(match.group(1), match.group(2))
        time_status = "EXPLICIT_FED_PRESS_RELEASE"
        time_source_url = source_url
    elif fallback_clock:
        clock = parse_clock(fallback_clock[0], fallback_clock[1])
        time_status = "EXPLICIT_FED_MINUTES_REFERENCE"
        time_source_url = fallback_time_source_url
    else:
        return None, "NO_EXPLICIT_RELEASE_TIME"
    local, utc = event_timestamp(event_date, clock)
    return {
        "event_type": "FOMC_STATEMENT",
        "event_name": "FOMC policy statement (supplemental/emergency)",
        "timestamp_et": local.isoformat(),
        "timestamp_utc": utc.isoformat(),
        "source_url": source_url,
        "time_source_url": time_source_url or source_url,
        "source_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "source_family": "Federal_Reserve_FOMC_press_release",
        "time_status": time_status,
    }, None


def derive_related_fomc_events(meeting_date: date, html: str, source_url: str):
    """Return SEP and press-conference events not represented by the statement time.

    Historical timing regimes are grounded in Federal Reserve publications:
    2011-2012 SEP releases were separate from the statement, and press
    conferences accompanied SEP meetings. Since March 2013, statements/SEP
    share 14:00 ET and press conferences start at 14:30 ET. Since March 2018,
    press conferences follow every scheduled meeting.
    """
    lower = visible_text(html).lower()
    has_sep = ("summary of economic projections" in lower
               or "projections materials" in lower
               or meeting_date == date(2011, 4, 27))
    timing_source = (
        "https://www.federalreserve.gov/econres/notes/feds-notes/"
        "questions-and-answers-the-information-content-of-the-post-fomc-meeting-press-conference-20211012.html"
    )
    source_hash = hashlib.sha256(html.encode("utf-8")).hexdigest()
    rows = []

    def add(event_type, event_name, clock, status):
        local, utc = event_timestamp(meeting_date, clock)
        rows.append({
            "event_type": event_type,
            "event_name": event_name,
            "timestamp_et": local.isoformat(),
            "timestamp_utc": utc.isoformat(),
            "source_url": source_url,
            "time_source_url": timing_source,
            "source_sha256": source_hash,
            "source_family": "Federal_Reserve_FOMC_minutes_and_timing_note",
            "time_status": status,
        })

    if date(2011, 4, 27) <= meeting_date <= date(2012, 12, 31) and has_sep:
        if meeting_date == date(2011, 4, 27):
            sep_clock = datetime.strptime("2:15 pm", "%I:%M %p").time()
            press_clock = sep_clock
        else:
            sep_clock = datetime.strptime("2:00 pm", "%I:%M %p").time()
            press_clock = datetime.strptime("2:30 pm", "%I:%M %p").time()
        add("FOMC_SEP", "Summary of Economic Projections release", sep_clock,
            "INFERRED_FED_2011_2012_SEP_TIME")
        add("FOMC_PRESS_CONFERENCE", "FOMC Chair press conference", press_clock,
            "INFERRED_FED_2011_2012_PRESS_CONFERENCE_TIME")
    elif date(2013, 3, 20) <= meeting_date < date(2018, 3, 21) and has_sep:
        add("FOMC_PRESS_CONFERENCE", "FOMC Chair press conference",
            datetime.strptime("2:30 pm", "%I:%M %p").time(),
            "INFERRED_FED_POST_2013_SEP_PRESS_CONFERENCE_TIME")
    elif meeting_date >= date(2018, 3, 21):
        add("FOMC_PRESS_CONFERENCE", "FOMC Chair press conference",
            datetime.strptime("2:30 pm", "%I:%M %p").time(),
            "INFERRED_FED_POST_MARCH_2018_PRESS_CONFERENCE_TIME")
    return rows


def build_calendar(start_date: date, end_date: date, session=None, pause_seconds=0.15):
    if end_date < start_date:
        raise ValueError("end_date must be on or after start_date")
    if session is None:
        session = requests.Session()
        retry = Retry(
            total=4, connect=3, read=3, status=3, backoff_factor=0.75,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
        )
        session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers.update({"User-Agent": "XAUUSD-Research-Backtest/1.0 (historical event calendar audit)"})
    records, unresolved = [], []

    for year in range(start_date.year, end_date.year + 1):
        url = BLS_YEAR_URL.format(year=year)
        response = session.get(url, timeout=45)
        response.raise_for_status()
        parsed = parse_bls_schedule(year, response.text, url)
        records.extend(parsed)
        time.sleep(pause_seconds)

    fomc_pages = []
    for year in range(max(2003, start_date.year), min(2020, end_date.year) + 1):
        url = FED_YEAR_URL.format(year=year)
        response = session.get(url, timeout=45)
        response.raise_for_status()
        fomc_pages.extend(extract_minutes_urls(response.text, url))
        time.sleep(pause_seconds)
    if end_date.year >= 2021:
        response = session.get(FED_CURRENT_URL, timeout=45)
        response.raise_for_status()
        fomc_pages.extend(extract_minutes_urls(response.text, FED_CURRENT_URL))

    # Supplement the minutes crawler with major emergency/special FOMC statements
    # that are not reliably represented as ordinary scheduled-meeting minutes.
    for spec in UNSCHEDULED_FOMC_STATEMENTS:
        if not start_date <= spec["date"] <= end_date:
            continue
        response = session.get(spec["url"], timeout=45)
        if response.status_code == 404:
            unresolved.append({"source_url": spec["url"], "reason": "STATEMENT_PAGE_404"})
            continue
        response.raise_for_status()
        record, reason = parse_fomc_statement_page(
            response.text, spec["url"], spec["date"],
            fallback_clock=spec.get("fallback_clock"),
            fallback_time_source_url=spec.get("time_source_url"),
        )
        if record:
            records.append(record)
        else:
            unresolved.append({"source_url": spec["url"], "reason": reason})
        time.sleep(pause_seconds)

    fomc_pages = sorted(set(fomc_pages))
    for url in fomc_pages:
        response = session.get(url, timeout=45)
        if response.status_code == 404:
            unresolved.append({"source_url": url, "reason": "MINUTES_PAGE_404"})
            continue
        response.raise_for_status()
        record, reason = parse_fomc_minutes(response.text, url)
        if record:
            records.append(record)
            records.extend(derive_related_fomc_events(
                datetime.fromisoformat(record["timestamp_et"]).date(), response.text, url
            ))
        else:
            unresolved.append({"source_url": url, "reason": reason})
        time.sleep(pause_seconds)

    # Keep only events inside the archived candle range and de-duplicate by event type/time.
    start_utc = datetime.combine(start_date, datetime.min.time()).replace(tzinfo=UTC)
    end_utc = datetime.combine(end_date, datetime.max.time()).replace(tzinfo=UTC)
    kept = []
    seen = set()
    for row in records:
        ts = datetime.fromisoformat(row["timestamp_utc"])
        if not start_utc <= ts <= end_utc:
            continue
        key = (row["event_type"], row["timestamp_utc"])
        if key in seen:
            continue
        seen.add(key)
        kept.append(row)
    kept.sort(key=lambda x: (x["timestamp_utc"], x["event_type"]))
    return kept, unresolved


def expected_month_keys(start_date: date, end_date: date):
    keys = []
    cursor = date(start_date.year, start_date.month, 1)
    final = date(end_date.year, end_date.month, 1)
    while cursor <= final:
        keys.append(f"{cursor.year:04d}-{cursor.month:02d}")
        cursor = date(cursor.year + (cursor.month == 12),
                      1 if cursor.month == 12 else cursor.month + 1, 1)
    return keys


def validate_bls_month_coverage(records, start_date: date, end_date: date):
    """Require exactly one scheduled NFP and CPI release in every covered month."""
    expected = expected_month_keys(start_date, end_date)
    by_type = {}
    for event_type in ("NFP", "CPI"):
        counts = {}
        for row in records:
            if row.get("event_type") != event_type:
                continue
            month = row["timestamp_et"][:7]
            counts[month] = counts.get(month, 0) + 1
        by_type[event_type] = {
            "expected_months": len(expected),
            "observed_months": sum(1 for month in expected if counts.get(month, 0) > 0),
            "missing_months": [month for month in expected if counts.get(month, 0) == 0],
            "duplicate_months": [month for month in expected if counts.get(month, 0) > 1],
            "events_outside_expected_months": sorted(set(counts) - set(expected)),
        }
    return {"expected_months": expected, "by_type": by_type}


def write_outputs(records, unresolved, output_dir: Path, start_date: date, end_date: date):
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"us_high_impact_events_{start_date}_{end_date}.csv"
    json_path = output_dir / f"us_high_impact_events_{start_date}_{end_date}.json"
    fields = ["event_type", "event_name", "timestamp_et", "timestamp_utc", "source_url",
              "time_source_url", "source_sha256", "source_family", "time_status"]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    bls_coverage = validate_bls_month_coverage(records, start_date, end_date)
    bls_coverage_failed = any(
        item["missing_months"] or item["duplicate_months"] or item["events_outside_expected_months"]
        for item in bls_coverage["by_type"].values()
    )
    report = {
        "status": ("BLOCKED_UNRESOLVED_FOMC_PAGES" if unresolved else
                   "BLOCKED_BLS_MONTH_COVERAGE" if bls_coverage_failed else
                   "PASS_WITH_INFERRED_FOMC_TIMES" if any(x["time_status"].startswith("INFERRED_") for x in records)
                   else "PASS"),
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_events": len(records),
        "counts_by_type": {},
        "counts_by_time_status": {},
        "bls_month_coverage": bls_coverage,
        "fomc_events_by_year": {},
        "unresolved_fomc_pages": unresolved,
        "csv_file": csv_path.name,
        "csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "sources": [
            "https://www.bls.gov/bls/archived_sched.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm",
            FED_CURRENT_URL,
            "https://www.federalreserve.gov/econres/notes/feds-notes/questions-and-answers-the-information-content-of-the-post-fomc-meeting-press-conference-20211012.html",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20080122b.htm",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20081008a.htm",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a.htm",
            "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200323a.htm",
            "https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf",
        ],
        "blackout_rule": "Exclude entries with execution/confirmation timestamp within +/-15 minutes of the event timestamp.",
        "limitations": [
            "FOMC statement times are explicit when recorded in minutes; otherwise a historically documented time-regime inference is flagged in time_status and linked to the Fed research source.",
            "Inferred FOMC timestamps should be sensitivity-tested with a wider blackout window; they are not equivalent to explicit minute-level release times.",
            "FOMC SEP releases and press-conference starts are added as separate events when their historical timing regime is documented; some timestamps are inferred and explicitly flagged.",
            "Unscheduled emergency FOMC announcements are not exhaustively enumerated by the regular-meeting minutes crawler and require a separate exception list.",
            "When minutes omit an exact statement release time, the script uses a clearly flagged historical time-regime inference documented by Federal Reserve research; those rows are not represented as explicit timestamps.",
            "The event calendar contains release timestamps, not the content or surprise magnitude of the releases.",
        ],
    }
    for row in records:
        report["counts_by_type"][row["event_type"]] = report["counts_by_type"].get(row["event_type"], 0) + 1
        report["counts_by_time_status"][row["time_status"]] = report["counts_by_time_status"].get(row["time_status"], 0) + 1
        if row["event_type"].startswith("FOMC_"):
            year = row["timestamp_et"][:4]
            year_counts = report["fomc_events_by_year"].setdefault(year, {})
            year_counts[row["event_type"]] = year_counts.get(row["event_type"], 0) + 1
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return csv_path, json_path, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2003-05-01")
    parser.add_argument("--end", default="2026-11-30")
    parser.add_argument("--output-dir", default="data/events")
    parser.add_argument("--pause-seconds", type=float, default=0.15)
    args = parser.parse_args()
    start_date = date.fromisoformat(args.start)
    end_date = date.fromisoformat(args.end)
    records, unresolved = build_calendar(start_date, end_date, pause_seconds=args.pause_seconds)
    csv_path, json_path, report = write_outputs(records, unresolved, Path(args.output_dir), start_date, end_date)
    print(json.dumps(report, indent=2))
    print("EVENT_CALENDAR_CSV:", csv_path)
    print("EVENT_CALENDAR_JSON:", json_path)
    print("XAUUSD_US_HIGH_IMPACT_EVENT_CALENDAR:", report["status"])


if __name__ == "__main__":
    main()
