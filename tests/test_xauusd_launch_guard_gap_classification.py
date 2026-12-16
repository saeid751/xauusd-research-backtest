import pytest

from scripts.classify_xauusd_launch_guard_gaps import (
    classify_inventory,
    classify_regime,
    gap_bounds,
    parse_utc,
)

LAUNCH = parse_utc("2011-04-10T22:00:00Z")


def test_prelaunch_interval_is_not_mislabeled_as_closed() -> None:
    result = classify_regime(
        parse_utc("2005-05-07T00:00:00Z"),
        parse_utc("2005-05-08T23:59:00Z"),
        LAUNCH,
    )
    assert result["regime_class"] == "PRE_LAUNCH_ONLY"
    assert result["prelaunch_minutes"] == result["missing_minutes"]
    assert result["postlaunch_minutes"] == 0


def test_postlaunch_interval_is_separated_from_prelaunch_regime() -> None:
    result = classify_regime(
        parse_utc("2011-04-10T22:00:00Z"),
        parse_utc("2011-04-10T22:02:00Z"),
        LAUNCH,
    )
    assert result["regime_class"] == "POST_LAUNCH_ONLY"
    assert result["prelaunch_minutes"] == 0
    assert result["postlaunch_minutes"] == 3


def test_crossing_interval_splits_minutes_exactly_at_launch() -> None:
    result = classify_regime(
        parse_utc("2011-04-10T21:58:00Z"),
        parse_utc("2011-04-10T22:02:00Z"),
        LAUNCH,
    )
    assert result["regime_class"] == "CROSSES_LAUNCH"
    assert result["prelaunch_minutes"] == 2
    assert result["postlaunch_minutes"] == 3
    assert result["prelaunch_minutes"] + result["postlaunch_minutes"] == result["missing_minutes"]


def test_from_to_schema_uses_only_missing_minutes_between_present_bars() -> None:
    start, end = gap_bounds({
        "from": "2011-04-10T21:59:00Z",
        "to": "2011-04-10T22:02:00Z",
    })
    assert start == parse_utc("2011-04-10T22:00:00Z")
    assert end == parse_utc("2011-04-10T22:01:00Z")


def test_inventory_counts_791_20_1_without_calling_any_gap_a_closure() -> None:
    gaps = []
    for i in range(791):
        day = (i % 28) + 1
        gaps.append({
            "missing_start_utc": f"2005-01-{day:02d}T00:00:00Z",
            "missing_end_utc": f"2005-01-{day:02d}T00:00:00Z",
            "status": "UNVERIFIED",
        })
    for i in range(20):
        day = (i % 28) + 1
        gaps.append({
            "missing_start_utc": f"2012-01-{day:02d}T00:00:00Z",
            "missing_end_utc": f"2012-01-{day:02d}T00:00:00Z",
            "status": "UNVERIFIED",
        })
    gaps.append({
        "missing_start_utc": "2011-04-10T21:59:00Z",
        "missing_end_utc": "2011-04-10T22:00:00Z",
        "status": "UNVERIFIED",
    })
    report = classify_inventory({"sides": {"BID": {"gaps": gaps}}}, "test-sha256")
    classes = report["sides"]["BID"]["classes"]
    assert report["sides"]["BID"]["gap_runs"] == 812
    assert classes == {
        "PRE_LAUNCH_ONLY": 791,
        "POST_LAUNCH_ONLY": 20,
        "CROSSES_LAUNCH": 1,
    }
    assert all(gap["source_status"] == "UNVERIFIED" for gap in report["sides"]["BID"]["gaps"])
    assert report["mode"] == "READ_ONLY_NO_CLOSURE_INFERENCE"


def test_naive_timestamp_is_rejected() -> None:
    with pytest.raises(ValueError, match="timezone"):
        parse_utc("2011-04-10T22:00:00")
