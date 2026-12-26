#!/usr/bin/env python3
"""Validate gap classification entries and catch audit bugs.

Supports both ``duration_hours`` (used by audit_mt5_full_history.py) and
``gap_hours`` (legacy) field names.  When both are present they must agree.
"""
from __future__ import annotations
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Maximum allowed span for each classification (in hours)
_MAX_WEEKEND_HOURS = 168   # 7 days
_MAX_HOLIDAY_HOURS = 336  # 14 days
_MAX_SHORT_HOURS = 720     # 30 days

_VALID_CLASSIFICATIONS = {
    "WEEKEND", "WEEKEND_HOLIDAY", "HOLIDAY", "SESSION_BREAK",
    "DAILY_CLOSURE", "UNEXPLAINED", "UNEXPLAINED_LONG",
    "UNEXPLAINED_MULTI_DAY",
}

_TS_FORMATS = (
    "%Y-%m-%dT%H:%M:%S%z",
    "%Y-%m-%dT%H:%M:%S.%f%z",
    "%Y-%m-%dT%H:%M:%SZ",
    "%Y-%m-%d %H:%M:%S%z",
    "%Y-%m-%d %H:%M:%S",
)


def _parse_ts(value):
    """Parse a timestamp string into a timezone-aware datetime. Raises ValueError on failure."""
    if value is None:
        raise ValueError("timestamp is None")
    if not isinstance(value, str):
        raise ValueError(f"timestamp must be a string, got {type(value).__name__}")
    value = value.strip()
    if not value:
        raise ValueError("timestamp is empty")
    # Handle trailing Z
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    for fmt in _TS_FORMATS:
        try:
            dt = datetime.strptime(value, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    raise ValueError(f"invalid timestamp format: {value!r}")


def _get_duration_field(gap):
    """Extract the recorded duration in hours. Returns None if neither field exists."""
    has_dur = "duration_hours" in gap
    has_gap = "gap_hours" in gap
    if not has_dur and not has_gap:
        return None, False
    if has_dur and has_gap:
        d = gap["duration_hours"]
        g = gap["gap_hours"]
        if d is None or g is None:
            raise ValueError("duration field is null")
        if not isinstance(d, (int, float)) or not isinstance(g, (int, float)):
            raise ValueError("duration field must be numeric")
        if abs(float(d) - float(g)) > 1e-9:
            raise ValueError(
                f"duration_hours ({d}) and gap_hours ({g}) disagree"
            )
        return float(d), True
    if has_dur:
        d = gap["duration_hours"]
        if d is None:
            raise ValueError("duration_hours is null")
        if not isinstance(d, (int, float)):
            raise ValueError("duration_hours must be numeric")
        return float(d), True
    g = gap["gap_hours"]
    if g is None:
        raise ValueError("gap_hours is null")
    if not isinstance(g, (int, float)):
        raise ValueError("gap_hours must be numeric")
    return float(g), True


def validate_gap_entry(gap: dict) -> list[str]:
    """Return list of validation errors for a single gap entry."""
    errors = []

    if not isinstance(gap, dict):
        return ["gap entry must be a dict"]

    cls = gap.get("classification")
    if cls is None:
        errors.append("missing 'classification' field")
        cls = ""
    elif not isinstance(cls, str):
        errors.append(f"'classification' must be a string, got {type(cls).__name__}")
        cls = str(cls)

    from_raw = gap.get("from_utc")
    to_raw = gap.get("to_utc")
    if from_raw is None:
        errors.append("missing 'from_utc' field")
    if to_raw is None:
        errors.append("missing 'to_utc' field")

    # Parse timestamps if present
    from_ts = None
    to_ts = None
    if from_raw is not None:
        try:
            from_ts = _parse_ts(from_raw)
        except ValueError as e:
            errors.append(f"invalid from_utc: {e}")
    if to_raw is not None:
        try:
            to_ts = _parse_ts(to_raw)
        except ValueError as e:
            errors.append(f"invalid to_utc: {e}")

    # Compute actual duration from timestamps
    actual_hours = None
    if from_ts is not None and to_ts is not None:
        delta = (to_ts - from_ts).total_seconds()
        if delta < 0:
            errors.append(f"negative duration: to_utc is before from_utc ({delta}s)")
        actual_hours = delta / 3600.0

    # Get recorded duration
    try:
        recorded_hours, has_recorded = _get_duration_field(gap)
    except ValueError as e:
        errors.append(str(e))
        recorded_hours = None
        has_recorded = False

    if not has_recorded:
        errors.append("missing duration field (expected 'duration_hours' or 'gap_hours')")

    # Cross-check recorded vs computed
    if actual_hours is not None and recorded_hours is not None:
        if abs(actual_hours - recorded_hours) > 0.0005:
            errors.append(
                f"recorded duration ({recorded_hours}h) does not match "
                f"computed duration ({round(actual_hours, 4)}h) from timestamps"
            )

    # Use actual duration if available, otherwise recorded
    dur = actual_hours if actual_hours is not None else recorded_hours

    # Classification-specific checks
    if dur is not None:
        # Multi-year gaps must never be WEEKEND or HOLIDAY
        if dur > 8760 and cls in ("WEEKEND", "WEEKEND_HOLIDAY", "HOLIDAY", "SESSION_BREAK"):
            errors.append(
                f"gap spans {round(dur, 1)}h (>1 year) but classified as {cls}; impossible"
            )

        # WEEKEND / WEEKEND_HOLIDAY must not span more than 7 days
        if cls in ("WEEKEND", "WEEKEND_HOLIDAY") and dur > _MAX_WEEKEND_HOURS:
            errors.append(
                f"gap spans {round(dur, 4)}h but classified as {cls}; "
                f"exceeds 7-day (168h) limit; likely misclassified"
            )

        # HOLIDAY must not span more than 14 days
        if cls == "HOLIDAY" and dur > _MAX_HOLIDAY_HOURS:
            errors.append(
                f"gap spans {round(dur, 4)}h but classified as HOLIDAY; "
                f"exceeds 14-day (336h) limit; likely misclassified"
            )

        # Any gap over 30 days should not be a short classification
        if dur > _MAX_SHORT_HOURS and cls in ("WEEKEND", "WEEKEND_HOLIDAY", "HOLIDAY", "SESSION_BREAK", "DAILY_CLOSURE"):
            errors.append(
                f"gap spans {round(dur, 4)}h but classified as {cls}; "
                f"exceeds 30-day (720h) limit; impossible for this classification"
            )

        # SESSION_BREAK must be < 3 hours
        if cls == "SESSION_BREAK" and dur >= 3:
            errors.append(
                f"gap spans {round(dur, 4)}h but classified as SESSION_BREAK; "
                f"must be < 3h"
            )

        # Negative or zero duration
        if dur <= 0:
            errors.append(f"duration must be positive, got {dur}h")

    # Validate classification is known
    if cls and cls not in _VALID_CLASSIFICATIONS:
        errors.append(f"unknown classification: {cls!r}")

    return errors


def validate_gap_file(path: Path) -> list[str]:
    """Validate all gaps in a JSON file. Returns list of errors."""
    errors = []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        gaps = data
    elif isinstance(data, dict):
        if "gaps" in data:
            gaps = data["gaps"]
        elif "gap_ledger" in data:
            gaps = data["gap_ledger"]
        else:
            return ["gap data must be a list or contain 'gaps'/'gap_ledger' key"]
    else:
        return ["gap data must be a list"]
    if not isinstance(gaps, list):
        return ["gap data must be a list"]
    for i, gap in enumerate(gaps):
        for e in validate_gap_entry(gap):
            errors.append(f"gap[{i}]: {e}")
    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate_gap_classification.py <gap_file.json>")
        return 1
    path = Path(sys.argv[1])
    errors = validate_gap_file(path)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print(f"OK: {path} passed validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
