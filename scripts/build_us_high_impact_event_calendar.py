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
FOMC_PRESS_CONF_DATE = re.compile(r"fomcpresconf(\d{8})\.htm", re.I)
FOMC_PRESS_CONF_LINK = re.compile(r"""<a[^>]+href=["']([^"']*fomcpresconf\d{8}\.htm[^"']*)["'][^>]*>(.*?)</a>""", re.I | re.S)
FOMC_PROJECTIONS_RELEASE_TIME = re.compile(
    r"Projections Materials.{0,300}?Released\s+[A-Za-z]+\s+\d{1,2},\s+\d{4}\s+at\s+(\d{1,2}:\d{2}\s*[ap]\.m\.)",
    re.I | re.S,
)
FOMC_PRESS_RELEASE_TIME = re.compile(
    r"For release at\s+(\d{1,2}:\d{2})\s*([ap])\.?m\.?\s*(?:EDT|EST|ET)?",
    re.I,
)
SUPPLEMENTAL_FOMC_STATEMENTS = [
    {"date": "2008-10-08", "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20081008a.htm"},
    {"date": "2020-03-03", "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm"},
    {"date": "2020-03-15", "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a.htm"},
    {"date": "2020-03-23", "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20200323a.htm"},
    {
        "date": "2008-01-22",
        "url": "https://www.federalreserve.gov/newsevents/pressreleases/monetary20080122b.htm",
        "fallback_clock": ("8:30", "am"),
        "fallback_time_source_url": "https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20080130.pdf",
    },
]
FOMC_TIMING_RESEARCH_URL = "https://www.federalreserve.gov/econres/notes/feds-notes/questions-and-answers-the-information-content-of-the-post-fomc-meeting-press-conference-20211012.html"
FOMC_RELEASE_TIME = re.compile(
    r"statement.{0,180}?to be released at\s+(\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?))",
    re.I | re.S,
)


class VisibleText(HTMLParser):
    BLOCKS = {"br", "p", "div", "pre", "tr", "li", "h1", "h2", "h3", "h4"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip_depth += 1
        if not self.skip_depth and tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip_depth:
            self.skip_depth -= 1
        if not self.skip_depth and tag in ("td", "th"):
            self.parts.append(" ")
        if not self.skip_depth and tag in self.BLOCKS:
            self.parts.append("\\n")

    def handle_data(self, data):
        if not self.skip_depth:
            # Whitespace/newlines between BLS table cells are separators, not
            # row boundaries; only structural block tags create line breaks.
            normalized = re.sub(r"\\s+", " ", data)
            if normalized:
                self.parts.append(normalized)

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


def extract_press_conference_urls(html: str, page_url: str):
    records = []
    page_sha = hashlib.sha256(html.encode("utf-8")).hexdigest()
    for match in FOMC_PRESS_CONF_LINK.finditer(html):
        url = urljoin(page_url, match.group(1))
        date_match = FOMC_PRESS_CONF_DATE.search(url)
        if date_match:
            meeting_date = datetime.strptime(date_match.group(1), "%Y%m%d").date()
            records.append({
                "meeting_date": meeting_date,
                "source_url": url,
                "calendar_page_url": page_url,
                "calendar_page_sha256": page_sha,
            })
    return records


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
        if date(2011, 1, 1) <= meeting_date < date(2013, 1, 1) and "summary of economic projections" in lower:
            clock = datetime.strptime("12:30 pm", "%I:%M %p").time()
            time_status = "INFERRED_FED_2011_2012_SEP_STATEMENT"
        elif meeting_date >= date(2013, 3, 1):
            clock = datetime.strptime("2:00 pm", "%I:%M %p").time()
            time_status = "INFERRED_FED_POST_MARCH_2013_PATTERN"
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





def parse_fomc_statement_page(
    html: str,
    source_url: str,
    meeting_date: date,
    fallback_clock=None,
    fallback_time_source_url=None,
):
    text = visible_text(html)
    match = FOMC_PRESS_RELEASE_TIME.search(text)
    if match:
        clock = parse_clock(match.group(1), match.group(2) + "m")
        time_status = "EXPLICIT_FED_PRESS_RELEASE"
        time_source_url = source_url
    elif fallback_clock:
        clock = parse_clock(fallback_clock[0], fallback_clock[1])
        time_status = "EXPLICIT_FED_MINUTES_REFERENCE"
        time_source_url = fallback_time_source_url or source_url
    else:
        return None, "NO_EXPLICIT_RELEASE_TIME_OR_FALLBACK"
    local, utc = event_timestamp(meeting_date, clock)
    return {
        "event_type": "FOMC_STATEMENT",
        "event_name": "FOMC policy statement (supplemental release)",
        "timestamp_et": local.isoformat(),
        "timestamp_utc": utc.isoformat(),
        "source_url": source_url,
        "time_source_url": time_source_url,
        "source_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "source_family": "Federal_Reserve_FOMC_press_release",
        "time_status": time_status,
    }, None


def validate_bls_month_coverage(records, start_date: date, end_date: date):
    months = []
    cursor = date(start_date.year, start_date.month, 1)
    final = date(end_date.year, end_date.month, 1)
    while cursor <= final:
        months.append(cursor.strftime("%Y-%m"))
        cursor = date(cursor.year + (cursor.month == 12), 1 if cursor.month == 12 else cursor.month + 1, 1)
    by_type = {}
    for event_type in ("NFP", "CPI"):
        counts = {}
        for record in records:
            if record.get("event_type") != event_type:
                continue
            month = str(record["timestamp_et"])[:7]
            counts[month] = counts.get(month, 0) + 1
        by_type[event_type] = {
            "observed_months": sum(1 for month in months if counts.get(month, 0) > 0),
            "missing_months": [month for month in months if counts.get(month, 0) == 0],
            "duplicate_months": [month for month in months if counts.get(month, 0) > 1],
            "counts_by_month": {month: counts.get(month, 0) for month in months},
        }
    by_type["status"] = "PASS" if all(
        not by_type[t]["missing_months"] and not by_type[t]["duplicate_months"]
        for t in ("NFP", "CPI")
    ) else "BLOCKED"
    return {"start_month": months[0], "end_month": months[-1], "expected_months": len(months), "by_type": by_type}


def derive_related_fomc_events(
    meeting_date: date,
    minutes_html: str,
    source_url: str,
    has_press_conference=None,
    press_conference_url=None,
):
    lower = visible_text(minutes_html).lower()
    has_sep = "summary of economic projections" in lower or (
        meeting_date.year >= 2013 and meeting_date.month in (3, 6, 9, 12)
    )
    if has_press_conference is None:
        if meeting_date.year >= 2019:
            has_press_conference = True
        elif 2011 <= meeting_date.year <= 2018:
            has_press_conference = has_sep
        else:
            has_press_conference = False
    sha = hashlib.sha256(minutes_html.encode("utf-8")).hexdigest()
    related = []
    if 2011 <= meeting_date.year <= 2012 and has_sep:
        sep_clock = datetime.strptime("2:15 pm" if meeting_date == date(2011, 4, 27) else "2:00 pm", "%I:%M %p").time()
        local, utc = event_timestamp(meeting_date, sep_clock)
        related.append({
            "event_type": "FOMC_SEP",
            "event_name": "FOMC Summary of Economic Projections release",
            "timestamp_et": local.isoformat(),
            "timestamp_utc": utc.isoformat(),
            "source_url": source_url,
            "time_source_url": FOMC_TIMING_RESEARCH_URL,
            "source_sha256": sha,
            "source_family": "Federal_Reserve_FOMC_SEP",
            "time_status": "INFERRED_FED_SEP_RELEASE_2011_2012",
        })
    if has_press_conference:
        press_clock = datetime.strptime("2:15 pm" if meeting_date == date(2011, 4, 27) else "2:30 pm", "%I:%M %p").time()
        local, utc = event_timestamp(meeting_date, press_clock)
        related.append({
            "event_type": "FOMC_PRESS_CONFERENCE",
            "event_name": "FOMC press conference",
            "timestamp_et": local.isoformat(),
            "timestamp_utc": utc.isoformat(),
            "source_url": press_conference_url or source_url,
            "time_source_url": FOMC_TIMING_RESEARCH_URL,
            "source_sha256": sha,
            "source_family": "Federal_Reserve_FOMC_press_conference",
            "time_status": "INFERRED_FED_PRESS_CONFERENCE_REGIME",
        })
    return related


def parse_fomc_press_conference(html: str, source_url: str, calendar_page_url: str):
    date_match = FOMC_PRESS_CONF_DATE.search(source_url)
    if not date_match:
        return None, "NO_MEETING_DATE_IN_PRESS_CONFERENCE_URL"
    meeting_date = datetime.strptime(date_match.group(1), "%Y%m%d").date()
    clock = datetime.strptime(
        "2:15 pm" if meeting_date == date(2011, 4, 27) else "2:30 pm",
        "%I:%M %p",
    ).time()
    time_status = (
        "INFERRED_FED_FIRST_PRESS_CONFERENCE_2011"
        if meeting_date == date(2011, 4, 27)
        else "INFERRED_FED_PRESS_CONFERENCE_REGIME"
    )
    local, utc = event_timestamp(meeting_date, clock)
    return {
        "event_type": "FOMC_PRESS_CONFERENCE",
        "event_name": "FOMC press conference",
        "timestamp_et": local.isoformat(),
        "timestamp_utc": utc.isoformat(),
        "source_url": source_url,
        "time_source_url": FOMC_TIMING_RESEARCH_URL,
        "source_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "source_family": "Federal_Reserve_FOMC_press_conference",
        "time_status": time_status,
    }, None


def fetch_page(session, url, attempts=4):
    last_error = None
    for attempt in range(attempts):
        try:
            response = session.get(url, timeout=45)
            if response.status_code == 404:
                return response
            if response.status_code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    if last_error:
        raise last_error
    raise RuntimeError(f"Unable to fetch {url} after {attempts} attempts")


def build_calendar(start_date: date, end_date: date, session=None, pause_seconds=0.15):
    session = session or requests.Session()
    session.headers.update({"User-Agent": "XAUUSD-Research-Backtest/1.0 (historical event calendar audit)"})
    records, unresolved, bls_records = [], [], []

    for year in range(start_date.year, end_date.year + 1):
        url = BLS_YEAR_URL.format(year=year)
        response = fetch_page(session, url)
        response.raise_for_status()
        parsed = parse_bls_schedule(year, response.text, url)
        records.extend(parsed)
        bls_records.extend(parsed)
        time.sleep(pause_seconds)
    bls_coverage = validate_bls_month_coverage(bls_records, start_date, end_date)
    if bls_coverage["by_type"]["status"] != "PASS":
        unresolved.append({
            "source_url": "https://www.bls.gov/bls/archived_sched.htm",
            "reason": "BLS_MONTH_COVERAGE_BLOCKED",
            "coverage": bls_coverage,
        })

    fomc_pages, press_conference_pages = [], []
    for year in range(max(2003, start_date.year), min(2020, end_date.year) + 1):
        url = FED_YEAR_URL.format(year=year)
        response = fetch_page(session, url)
        response.raise_for_status()
        fomc_pages.extend(extract_minutes_urls(response.text, url))
        press_conference_pages.extend(extract_press_conference_urls(response.text, url))
        time.sleep(pause_seconds)
    if end_date.year >= 2021:
        response = fetch_page(session, FED_CURRENT_URL)
        response.raise_for_status()
        fomc_pages.extend(extract_minutes_urls(response.text, FED_CURRENT_URL))
        press_conference_pages.extend(extract_press_conference_urls(response.text, FED_CURRENT_URL))

    press_by_date = {}
    for item in press_conference_pages:
        if start_date <= item["meeting_date"] <= end_date:
            press_by_date.setdefault(item["meeting_date"], item)
    for url in sorted(set(fomc_pages)):
        response = fetch_page(session, url)
        if response.status_code == 404:
            unresolved.append({"source_url": url, "reason": "MINUTES_PAGE_404"})
            continue
        response.raise_for_status()
        record, reason = parse_fomc_minutes(response.text, url)
        if record:
            records.append(record)
            date_match = FOMC_DATE.search(url)
            meeting_date = datetime.strptime(date_match.group(1), "%Y%m%d").date()
            press_item = press_by_date.get(meeting_date)
            related = derive_related_fomc_events(
                meeting_date,
                response.text,
                url,
                has_press_conference=False,
            )
            records.extend(related)
        else:
            unresolved.append({"source_url": url, "reason": reason})
        time.sleep(pause_seconds)

    seen_press = set()
    for item in sorted(press_conference_pages, key=lambda x: (x["meeting_date"], x["source_url"])):
        key = (item["meeting_date"], item["source_url"])
        if key in seen_press:
            continue
        seen_press.add(key)
        response = fetch_page(session, item["source_url"])
        if response.status_code == 404:
            unresolved.append({"source_url": item["source_url"], "reason": "PRESS_CONFERENCE_PAGE_404"})
            continue
        response.raise_for_status()
        record, reason = parse_fomc_press_conference(
            response.text, item["source_url"], item["calendar_page_url"]
        )
        if record:
            records.append(record)
        else:
            unresolved.append({"source_url": item["source_url"], "reason": reason})
        time.sleep(pause_seconds)

    for item in SUPPLEMENTAL_FOMC_STATEMENTS:
        event_date = date.fromisoformat(item["date"])
        if not start_date <= event_date <= end_date:
            continue
        response = fetch_page(session, item["url"])
        if response.status_code == 404:
            unresolved.append({"source_url": item["url"], "reason": "SUPPLEMENTAL_FOMC_STATEMENT_404"})
            continue
        response.raise_for_status()
        record, reason = parse_fomc_statement_page(
            response.text,
            item["url"],
            event_date,
            fallback_clock=item.get("fallback_clock"),
            fallback_time_source_url=item.get("fallback_time_source_url"),
        )
        if record:
            records.append(record)
        else:
            unresolved.append({"source_url": item["url"], "reason": reason})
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
    return kept, unresolved, bls_coverage


def write_outputs(records, unresolved, output_dir: Path, start_date: date, end_date: date, bls_coverage=None):
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"us_high_impact_events_{start_date}_{end_date}.csv"
    json_path = output_dir / f"us_high_impact_events_{start_date}_{end_date}.json"
    fields = ["event_type", "event_name", "timestamp_et", "timestamp_utc", "source_url",
              "time_source_url", "source_sha256", "source_family", "time_status"]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    report = {
        "status": ("BLOCKED_UNRESOLVED_FOMC_PAGES" if unresolved else
                   "PASS_WITH_INFERRED_FOMC_TIMES" if any(x["time_status"].startswith("INFERRED_") for x in records)
                   else "PASS"),
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_events": len(records),
        "counts_by_type": {},
        "counts_by_time_status": {},
        "unresolved_fomc_pages": unresolved,
        "bls_month_coverage": bls_coverage,
        "csv_file": csv_path.name,
        "csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "sources": [
            "https://www.bls.gov/bls/archived_sched.htm",
            "https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm",
            FED_CURRENT_URL,
            FOMC_TIMING_RESEARCH_URL,
        ],
        "time_zone_basis": "BLS release times and FOMC statement times are interpreted in America/New_York; UTC conversion uses IANA ZoneInfo and therefore applies historical DST rules.",
        "blackout_rule": "Exclude entries with execution/confirmation timestamp within +/-15 minutes of the event timestamp.",
        "limitations": [
            "FOMC statement times are explicit when recorded in minutes; otherwise a historically documented time-regime inference is flagged in time_status and linked to the Fed research source.",
            "Inferred FOMC timestamps should be sensitivity-tested with a wider blackout window; they are not equivalent to explicit minute-level release times.",
            "FOMC press conferences are separate events: only SEP meetings from 2011-2018, then every scheduled meeting from January 2019. The first 2011 press conference began at 2:15 p.m.; subsequent 2011-2012 conferences and all conferences from 2013 onward are at 2:30 p.m. SEP release timing is separate in 2011-2012 (2:00 p.m., except the first conference day at 2:15 p.m.); from March 2013 SEP and statement are jointly released at 2:00 p.m.",
            "The supplemental emergency FOMC statement list covers the documented 2008 and March 2020 releases currently enumerated in the source; it is not guaranteed exhaustive for every unscheduled statement.",
            "FOMC SEP and press-conference timestamps are separate event rows when the historical release regime requires it; the Federal Reserve timing note is the timing source.",
            "When minutes omit an exact release time, the script uses a clearly flagged historical time-regime inference documented by Federal Reserve research; those rows are not represented as explicit timestamps.",
            "The event calendar contains release timestamps, not the content or surprise magnitude of the releases.",
        ],
    }
    for row in records:
        report["counts_by_type"][row["event_type"]] = report["counts_by_type"].get(row["event_type"], 0) + 1
        report["counts_by_time_status"][row["time_status"]] = report["counts_by_time_status"].get(row["time_status"], 0) + 1
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return csv_path, json_path, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2003-05-05")
    parser.add_argument("--end", default="2026-11-30")
    parser.add_argument("--output-dir", default="data/events")
    args = parser.parse_args()
    start_date = date.fromisoformat(args.start)
    end_date = date.fromisoformat(args.end)
    records, unresolved, bls_coverage = build_calendar(start_date, end_date)
    csv_path, json_path, report = write_outputs(
        records, unresolved, Path(args.output_dir), start_date, end_date, bls_coverage
    )
    print(json.dumps(report, indent=2))
    print("EVENT_CALENDAR_CSV:", csv_path)
    print("EVENT_CALENDAR_JSON:", json_path)
    print("XAUUSD_US_HIGH_IMPACT_EVENT_CALENDAR:", report["status"])


if __name__ == "__main__":
    main()
