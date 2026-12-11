from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_canonical_archive_manifest_covers_all_complete_months() -> None:
    path = ROOT / "data/output/xauusd_all/manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    bundles = manifest["bundles"]
    assert manifest["total_months"] == 283
    assert len(bundles) == 283
    assert bundles[0]["month"] == "2003-05"
    assert bundles[-1]["month"] == "2026-11"
    names = []
    for bundle in bundles:
        for side in ("bid", "ask"):
            names.append(bundle[f"{side}_file"])
            assert bundle[f"{side}_sha256"]
            assert int(bundle[f"{side}_size"]) > 0
            assert int(bundle[f"{side}_rows"]) > 0
    assert len(names) == 566
    assert len(set(names)) == 566


def test_full_history_event_calendar_integrity_and_bls_coverage() -> None:
    calendar_dir = ROOT / "data/calendar"
    csv_path = calendar_dir / "us_high_impact_events_2003-05-01_2026-11-30.csv"
    metadata_path = calendar_dir / "us_high_impact_events_2003-05-01_2026-11-30.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    assert digest == metadata["csv_sha256"]
    assert metadata["status"] == "PASS_WITH_INFERRED_FOMC_TIMES"
    assert metadata["total_events"] == 885
    assert metadata["unresolved_fomc_pages"] == []
    assert metadata["counts_by_type"]["NFP"] == 282
    assert metadata["counts_by_type"]["CPI"] == 282
    assert metadata["counts_by_type"]["FOMC_STATEMENT"] == 193
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 885
    assert {"event_type", "timestamp_utc", "time_status"} <= set(rows[0])
    keys = [(row["event_type"], row["timestamp_utc"]) for row in rows]
    assert len(keys) == len(set(keys))
    coverage = metadata["bls_month_coverage"]["by_type"]
    for event_type in ("NFP", "CPI"):
        item = coverage[event_type]
        assert item["expected_reference_months"] == 283
        assert item["observed_reference_months"] == 282
        assert item["missing_reference_months"] == ["2025-10"]
        assert item["documented_cancelled_reference_months"] == ["2025-10"]
        assert item["unexplained_missing_reference_months"] == []


def test_documented_dukascopy_holiday_closures_are_excluded_from_session_calendar() -> None:
    import importlib
    import sys

    sys.path.insert(0, str(ROOT))
    import market_sessions

    market_sessions = importlib.reload(market_sessions)
    is_expected_regular_closure = market_sessions.is_expected_regular_closure
    session_open_minute_series = market_sessions.session_open_minute_series

    overrides_path = ROOT / "data/calendar/xauusd_documented_overrides.json"
    overrides = json.loads(overrides_path.read_text(encoding="utf-8"))
    entries = {item["id"]: item for item in overrides["entries"]}
    ids = (
        "dukascopy-xauusd-christmas-2012",
        "dukascopy-xauusd-christmas-2013",
        "dukascopy-xauusd-christmas-2015",
        "dukascopy-xauusd-new-year-2016",
    )
    for entry_id in ids:
        item = entries[entry_id]
        start = pd.Timestamp(item["start_utc"])
        end = pd.Timestamp(item["end_utc"])
        assert is_expected_regular_closure(
            start.to_pydatetime(), end.to_pydatetime(), tolerance_minutes=0
        ) is not None
        expected = session_open_minute_series(start, end)
        assert int(expected.sum()) == 0


def test_signal_specific_structural_stop_is_clamped_to_project_atr_bounds() -> None:
    import sys

    sys.path.insert(0, str(ROOT / "qa/scripts"))
    import importlib
    import backtest_xauusd_ema_baseline

    backtest_xauusd_ema_baseline = importlib.reload(backtest_xauusd_ema_baseline)
    resolve_risk_distance = backtest_xauusd_ema_baseline.resolve_risk_distance

    risk, source, reference = resolve_risk_distance(2000.0, 1, 10.0, 1990.0)
    assert risk == 10.0
    assert source == "signal_stop"
    assert reference == 1990.0

    risk, source, reference = resolve_risk_distance(2000.0, 1, 10.0, 1998.0)
    assert risk == 5.0
    assert source == "signal_stop_clamped"

    risk, source, reference = resolve_risk_distance(2000.0, -1, 10.0, 2025.0)
    assert risk == 20.0
    assert source == "signal_stop_clamped"

    risk, source, reference = resolve_risk_distance(2000.0, 1, 10.0, 2001.0)
    assert risk == 15.0
    assert source == "atr_fallback_wrong_side"
    assert reference == 2001.0

    risk, source, reference = resolve_risk_distance(2000.0, -1, 10.0, None)
    assert risk == 15.0
    assert source == "atr_fallback_missing"
    assert reference is None


def test_simulator_uses_signal_stop_price_and_preserves_atr_fallback() -> None:
    import sys

    sys.path.insert(0, str(ROOT / "qa/scripts"))
    import importlib
    import backtest_xauusd_ema_baseline

    backtest_xauusd_ema_baseline = importlib.reload(backtest_xauusd_ema_baseline)
    simulate = backtest_xauusd_ema_baseline.simulate

    index = pd.date_range("2025-01-06T12:00:00Z", periods=6, freq="min")
    bid = pd.DataFrame(
        {
            "open": [2000, 2000, 2000, 2000, 2022, 2022],
            "high": [2001, 2001, 2001, 2025, 2023, 2023],
            "low": [1999, 1999, 1999, 2020, 2021, 2021],
            "close": [2000, 2000, 2000, 2022, 2022, 2022],
        },
        index=index,
        dtype=float,
    )
    ask = bid + 0.5
    structural = pd.DataFrame(
        {"signal": [1], "atr": [10.0], "stop_price": [1990.0]},
        index=index[:1],
    )
    trade = simulate(bid, ask, structural, target_r=2.0)
    assert len(trade) == 1
    assert trade.iloc[0]["stop_distance_source"] == "signal_stop"
    assert trade.iloc[0]["stop_reference_price"] == 1990.0
    assert trade.iloc[0]["risk_per_unit"] == 10.5
    assert trade.iloc[0]["stop"] == 1990.0
    assert trade.iloc[0]["exit_reason"] == "target"
    assert abs(trade.iloc[0]["r_multiple"] - 2.0) < 1e-12

    fallback = pd.DataFrame(
        {"signal": [1], "atr": [10.0]},
        index=index[:1],
    )
    trade = simulate(bid, ask, fallback, target_r=2.0)
    assert len(trade) == 1
    assert trade.iloc[0]["stop_distance_source"] == "atr_fallback_missing"
    assert trade.iloc[0]["risk_per_unit"] == 15.0
    assert trade.iloc[0]["stop"] == 1985.5


def test_bid_to_ask_partner_filename_uses_exact_suffix() -> None:
    import importlib
    import sys

    sys.path.insert(0, str(ROOT))
    import scripts.build_xauusd_timeframes_flat as builder

    builder = importlib.reload(builder)
    assert builder.bid_to_ask_filename("XAUUSD_2003-05_M5_BID.parquet") == "XAUUSD_2003-05_M5_ASK.parquet"
    assert builder.bid_to_ask_filename("XAUUSD_2026-11_MN1_BID.parquet") == "XAUUSD_2026-11_MN1_ASK.parquet"
    try:
        builder.bid_to_ask_filename("XAUUSD_2003-05_M5_ASK.parquet")
    except ValueError:
        pass
    else:
        raise AssertionError("ASK filename must not be accepted as a BID input")
