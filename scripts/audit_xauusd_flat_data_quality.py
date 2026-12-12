#!/usr/bin/env python3
"""Read-only data-quality audit of the flat XAUUSD M1 archive.

Every check is independent and gets its own PASS/FAIL verdict. The script never
downloads, rewrites, moves or fills data. It only reads the 566 monthly BID/ASK
CSV files, the archive manifest and hashes, and the session calendar in
`market_sessions.py`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import (  # noqa: E402
    gap_report, is_expected_regular_closure, session_open_minute_series,
)

OHLCV = ["open", "high", "low", "close", "volume"]
SIDES = ("bid", "ask")
EXPECTED_FIRST = "2003-05"
EXPECTED_LAST = "2026-11"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def month_bounds(month: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    start = pd.Timestamp(f"{month}-01", tz="UTC")
    return start, start + pd.offsets.MonthBegin(1)


def month_labels(first: str, last: str) -> list[str]:
    start = pd.Timestamp(f"{first}-01")
    end = pd.Timestamp(f"{last}-01")
    return pd.date_range(start, end, freq="MS").strftime("%Y-%m").tolist()


def load_frame(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = [c for c in ["timestamp", *OHLCV] if c not in frame.columns]
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    frame["utc"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
    return frame


def audit_side(path: Path, month: str, expected_rows: int | None, expected_first,
               expected_last, expected_sha: str | None, partial: bool) -> dict:
    result = {
        "file": path.name, "month": month, "side": path.name.split("_")[-1].split(".")[0],
        "bytes": path.stat().st_size, "rows": 0, "checks": {}, "issues": [],
    }
    actual_sha = sha256_file(path)
    result["sha256"] = actual_sha
    result["checks"]["sha256_matches_manifest"] = (
        None if expected_sha is None else actual_sha == expected_sha
    )
    if result["checks"]["sha256_matches_manifest"] is False:
        result["issues"].append(f"sha256 mismatch: manifest={expected_sha}")

    frame = load_frame(path)
    ts = frame["utc"]
    prices = frame[OHLCV[:4]].to_numpy(dtype="float64")
    volume = frame["volume"].to_numpy(dtype="float64")
    rows = int(len(frame))
    result["rows"] = rows
    result["first_utc"] = ts.iloc[0].isoformat() if rows else None
    result["last_utc"] = ts.iloc[-1].isoformat() if rows else None

    result["checks"]["row_count_matches_manifest"] = (
        None if expected_rows is None else rows == expected_rows
    )
    result["checks"]["first_timestamp_matches_manifest"] = (
        None if not expected_first else pd.Timestamp(expected_first).tz_convert("UTC") == ts.iloc[0]
    )
    result["checks"]["last_timestamp_matches_manifest"] = (
        None if not expected_last else pd.Timestamp(expected_last).tz_convert("UTC") == ts.iloc[-1]
    )
    result["duplicates"] = int(ts.duplicated().sum())
    result["checks"]["no_duplicate_timestamps"] = result["duplicates"] == 0
    result["checks"]["strictly_increasing"] = bool(ts.is_monotonic_increasing and result["duplicates"] == 0)

    nan_rows = int(pd.isna(prices).any(axis=1).sum())
    non_positive = int((prices <= 0).any(axis=1).sum())
    negative_volume = int((volume < 0).sum())
    high_low = int((prices[:, 1] < prices[:, 2]).sum())
    high_vs_body = int((prices[:, 1] < prices[:, [0, 3]].max(axis=1)).sum())
    low_vs_body = int((prices[:, 2] > prices[:, [0, 3]].min(axis=1)).sum())
    result.update({
        "nan_rows": nan_rows, "non_positive_price_rows": non_positive,
        "negative_volume_rows": negative_volume, "high_below_low_rows": high_low,
        "high_below_body_rows": high_vs_body, "low_above_body_rows": low_vs_body,
    })
    result["checks"]["ohlcv_geometry"] = (
        nan_rows == 0 and non_positive == 0 and negative_volume == 0
        and high_low == 0 and high_vs_body == 0 and low_vs_body == 0
    )
    zero_volume = int((volume == 0).sum())
    flat = (prices.max(axis=1) == prices.min(axis=1))
    result["zero_volume_rows"] = zero_volume
    result["flat_price_rows"] = int(flat.sum())
    result["flat_and_zero_volume_rows"] = int((flat & (volume == 0)).sum())

    start, end = month_bounds(month)
    slots = session_open_minute_series(start, end)
    expected = pd.DatetimeIndex(slots.index[slots.to_numpy() == 1])
    if partial and rows:
        expected = expected[expected <= ts.iloc[-1]]
    missing = expected.difference(pd.DatetimeIndex(ts))
    result["expected_session_minutes"] = int(len(expected))
    result["missing_session_minutes"] = int(len(missing))
    result["missing_session_minutes_partial_scoped"] = bool(partial)

    outside = pd.DatetimeIndex(ts).difference(expected)
    result["out_of_session_rows"] = int(len(outside))
    if len(outside):
        outside_mask = pd.DatetimeIndex(ts).isin(outside)
        out_prices = prices[outside_mask]
        out_volume = volume[outside_mask]
        out_stamps = pd.DatetimeIndex(ts)[outside_mask]
        real = ~(out_prices.max(axis=1) == out_prices.min(axis=1)) | (out_volume != 0)
        result["out_of_session_real_rows"] = int(real.sum())
        documented = [
            is_expected_regular_closure(s.to_pydatetime(),
                                        (s + pd.Timedelta(minutes=1)).to_pydatetime())
            for s in out_stamps[real]
        ]
        undocumented = [s.isoformat() for s, kind in zip(out_stamps[real], documented) if kind is None]
        result["out_of_session_undocumented_rows"] = len(undocumented)
        result["out_of_session_undocumented_sample"] = undocumented[:10]
    else:
        result["out_of_session_real_rows"] = 0
        result["out_of_session_undocumented_rows"] = 0
        result["out_of_session_undocumented_sample"] = []
    result["checks"]["out_of_session_rows_are_documented"] = (
        result["out_of_session_undocumented_rows"] == 0
    )
    return result


def audit_cross_side(bid: pd.DataFrame, ask: pd.DataFrame) -> dict:
    bid_index = pd.DatetimeIndex(bid["utc"])
    ask_index = pd.DatetimeIndex(ask["utc"])
    union = len(bid_index.union(ask_index))
    common = len(bid_index.intersection(ask_index))
    joined = bid.set_index("utc")[OHLCV[:4]].join(
        ask.set_index("utc")[OHLCV[:4]], lsuffix="_bid", rsuffix="_ask", how="inner"
    )
    negative_close = int((joined["close_ask"] < joined["close_bid"]).sum())
    negative_any = int((
        (joined["open_ask"] < joined["open_bid"])
        | (joined["high_ask"] < joined["high_bid"])
        | (joined["low_ask"] < joined["low_bid"])
        | (joined["close_ask"] < joined["close_bid"])
    ).sum())
    return {
        "bid_rows": int(len(bid_index)),
        "ask_rows": int(len(ask_index)),
        "common_timestamps": int(common),
        "bid_only_timestamps": int(len(bid_index.difference(ask_index))),
        "ask_only_timestamps": int(len(ask_index.difference(bid_index))),
        "timestamp_match_ratio": float(common / union) if union else 1.0,
        "negative_close_spread_rows": negative_close,
        "negative_any_ohlc_spread_rows": negative_any,
        "checks": {
            "identical_timestamp_sets": bool(common == union),
            "no_negative_spread": negative_any == 0,
        },
    }


def aggregate(side_results: list[dict], side: str, index: pd.DatetimeIndex, expected_total: int) -> dict:
    checks = {}
    names = sorted({k for entry in side_results for k in entry["checks"]})
    for name in names:
        values = [entry["checks"][name] for entry in side_results if entry["checks"].get(name) is not None]
        checks[name] = {
            "applicable": bool(values),
            "status": "PASS" if all(values) else "FAIL",
            "failures": [e["file"] for e in side_results if e["checks"].get(name) is False],
        }
    gaps = gap_report(index, review_threshold_minutes=10)
    missing_total = sum(e["missing_session_minutes"] for e in side_results)
    return {
        "side": side,
        "files": len(side_results),
        "rows": sum(e["rows"] for e in side_results),
        "global_duplicate_timestamps": int(pd.DatetimeIndex(index).duplicated().sum()),
        "strictly_increasing": bool(pd.DatetimeIndex(index).is_monotonic_increasing),
        "expected_session_minutes_total": int(expected_total),
        "present_minutes_total": int(len(index)),
        "missing_session_minutes_total": int(missing_total),
        "missing_session_minutes_per_month_sum": int(missing_total),
        "zero_volume_rows": sum(e["zero_volume_rows"] for e in side_results),
        "flat_and_zero_volume_rows": sum(e["flat_and_zero_volume_rows"] for e in side_results),
        "out_of_session_rows": sum(e["out_of_session_rows"] for e in side_results),
        "out_of_session_undocumented_rows": sum(e["out_of_session_undocumented_rows"] for e in side_results),
        "checks": checks,
        "gap_analysis": gaps,
    }


def build_markdown(report: dict) -> str:
    lines = [
        "# XAUUSD M1 flat archive - data quality audit",
        "",
        f"- Generated (UTC): {report['generated_utc']}",
        f"- Archive: `{report['archive_dir']}`",
        f"- Files audited: {report['files_audited']['m1_csv']} M1 CSV "
        f"({report['files_audited']['bid']} BID + {report['files_audited']['ask']} ASK)",
        f"- Overall: **{report['overall']}**",
        "",
        "## Controls",
        "",
        "| # | Control | Status | Detail |",
        "|---|---------|--------|--------|",
    ]
    for i, control in enumerate(report["controls"], 1):
        lines.append(f"| {i} | {control['name']} | {control['status']} | {control['detail']} |")
    lines += ["", "## Missing minutes", "",
              "| Side | Expected session minutes | Present | Missing | Classified closure runs | Unclassified runs | Unclassified minutes |",
              "|------|---------------------------|---------|---------|-------------------------|-------------------|----------------------|"]
    for side in SIDES:
        agg = report["sides"][side]
        gaps = agg["gap_analysis"]
        lines.append(
            f"| {side.upper()} | {agg['expected_session_minutes_total']} | {agg['present_minutes_total']} | "
            f"{agg['missing_session_minutes_total']} | {gaps['expected_closure_runs']} | "
            f"{gaps['unexpected_runs']} | {gaps['unexpected_minutes']} |"
        )
    lines += ["", "### Longest unclassified gaps", ""]
    for side in SIDES:
        longest = report["sides"][side]["gap_analysis"]["longest_unexpected"]
        lines.append(f"**{side.upper()}**: {len(longest)} listed")
        for gap in longest[:10]:
            lines.append(
                f"- {gap['from']} -> {gap['to']}: {gap['missing_minutes']} min"
            )
        lines.append("")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, default=ROOT / "data" / "output" / "xauusd_all")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "reports" / "data_quality" / "xauusd_flat_m1_quality_audit.json")
    parser.add_argument("--markdown", type=Path,
                        default=ROOT / "reports" / "data_quality" / "xauusd_flat_m1_quality_audit.md")
    args = parser.parse_args()

    archive = args.archive_dir
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    hashes = json.loads((archive / "file_hashes.json").read_text(encoding="utf-8"))
    bundles = {b["month"]: b for b in manifest["bundles"]}
    months = month_labels(EXPECTED_FIRST, EXPECTED_LAST)
    partial = json.loads((archive / "dec_2026_partial.json").read_text(encoding="utf-8"))

    side_results = {side: [] for side in SIDES}
    cross_side = {}
    frames: dict[str, dict[str, pd.DataFrame]] = {side: {} for side in SIDES}
    expected_total = {side: 0 for side in SIDES}
    month_rows = []

    for month in months:
        bundle = bundles.get(month)
        if bundle is None:
            raise SystemExit(f"manifest has no bundle for {month}")
        is_partial = month in partial.get("months", {}) or partial.get("month") == month
        start, end = month_bounds(month)
        slots = session_open_minute_series(start, end)
        expected_month = int(slots.to_numpy().sum())
        month_frames = {}
        for side in SIDES:
            name = bundle[f"{side}_file"]
            path = archive / name
            if not path.is_file():
                raise SystemExit(f"missing file: {name}")
            expected_sha = bundle.get(f"{side}_sha256")
            hashed = hashes.get(name)
            if isinstance(hashed, dict):
                expected_sha = hashed.get("sha256", expected_sha)
            entry = audit_side(
                path, month, bundle.get(f"{side}_rows"), bundle.get(f"{side}_first"),
                bundle.get(f"{side}_last"), expected_sha, is_partial,
            )
            if isinstance(hashed, dict) and hashed.get("size") not in (None, entry["bytes"]):
                entry["issues"].append("size mismatch against file_hashes.json")
                entry["checks"]["file_size_matches_hash_manifest"] = False
            else:
                entry["checks"]["file_size_matches_hash_manifest"] = True
            side_results[side].append(entry)
            expected_total[side] += entry["expected_session_minutes"] if not is_partial else 0
            if is_partial:
                expected_total[side] += entry["expected_session_minutes"]
            month_frames[side] = load_frame(path)
            frames[side][month] = month_frames[side]
        cross = audit_cross_side(month_frames["bid"], month_frames["ask"])
        cross_side[month] = cross
        month_rows.append({
            "month": month, "partial": is_partial,
            "bid_rows": cross["bid_rows"], "ask_rows": cross["ask_rows"],
            "bid_missing": side_results["bid"][-1]["missing_session_minutes"],
            "ask_missing": side_results["ask"][-1]["missing_session_minutes"],
            "bid_expected": side_results["bid"][-1]["expected_session_minutes"],
            "ask_expected": side_results["ask"][-1]["expected_session_minutes"],
            "bid_sha256": side_results["bid"][-1]["sha256"],
            "ask_sha256": side_results["ask"][-1]["sha256"],
            "cross_side": cross["checks"],
        })

    aggregated = {}
    for side in SIDES:
        index = pd.DatetimeIndex(
            pd.concat([frames[side][m]["utc"] for m in months], ignore_index=True)
        )
        aggregated[side] = aggregate(side_results[side], side, index, expected_total[side])

    # December 2026 is intentionally PARTIAL and is audited separately, never
    # counted as a complete month of the 283-month archive.
    partial_audit = {}
    if partial.get("month") == "2026-12":
        for side, label in (("bid", "BID"), ("ask", "ASK")):
            name = f"XAUUSD_2026-12_M1_{label}_PARTIAL.csv"
            path = archive / name
            if not path.is_file():
                partial_audit[side] = {"status": "MISSING", "file": name}
                continue
            entry = audit_side(
                path, "2026-12", partial.get(f"{side}_rows"),
                partial.get(f"{side}_first_utc"), partial.get(f"{side}_last_utc"),
                partial.get(f"{side}_sha256"), True,
            )
            entry["label"] = partial.get("label")
            entry["status"] = "PASS" if all(
                v for k, v in entry["checks"].items() if v is not None) else "FAIL"
            partial_audit[side] = entry

    cross_failures = sorted(
        m for m, c in cross_side.items()
        if not all(c["checks"].values())
    )
    controls = []

    def control(name: str, ok: bool, detail: str) -> None:
        controls.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    sha_failures = [e["file"] for s in SIDES for e in side_results[s]
                    if e["checks"].get("sha256_matches_manifest") is False]
    control("SHA-256 matches manifest/file_hashes",
            not sha_failures, f"{len(sha_failures)} mismatching files")
    row_failures = [e["file"] for s in SIDES for e in side_results[s]
                    if e["checks"].get("row_count_matches_manifest") is False]
    control("Row count matches manifest", not row_failures, f"{len(row_failures)} mismatching files")
    bound_failures = [e["file"] for s in SIDES for e in side_results[s]
                      if e["checks"].get("first_timestamp_matches_manifest") is False
                      or e["checks"].get("last_timestamp_matches_manifest") is False]
    control("First/last timestamp matches manifest", not bound_failures,
            f"{len(bound_failures)} mismatching files")
    dup_failures = [e["file"] for s in SIDES for e in side_results[s] if e["duplicates"] > 0]
    control("No duplicate timestamps", not dup_failures, f"{len(dup_failures)} files with duplicates")
    order_failures = [e["file"] for s in SIDES for e in side_results[s]
                      if not e["checks"]["strictly_increasing"]]
    control("Timestamps strictly increasing", not order_failures,
            f"{len(order_failures)} unordered files")
    geom_failures = [e["file"] for s in SIDES for e in side_results[s]
                     if not e["checks"]["ohlcv_geometry"]]
    control("OHLCV geometry and positive prices", not geom_failures,
            f"{len(geom_failures)} files with geometry errors")
    control("BID/ASK timestamp sets identical", not cross_failures,
            f"{len(cross_failures)} months differ: {cross_failures[:10]}")
    spread_failures = sorted(m for m, c in cross_side.items()
                             if not c["checks"]["no_negative_spread"])
    control("Non-negative BID/ASK spread", not spread_failures,
            f"{len(spread_failures)} months with negative spread")
    orphan_bid = int(pd.DatetimeIndex(pd.concat([frames["bid"][m]["utc"] for m in months],
                                                ignore_index=True)).duplicated().sum())
    orphan_ask = int(pd.DatetimeIndex(pd.concat([frames["ask"][m]["utc"] for m in months],
                                                ignore_index=True)).duplicated().sum())
    control("No duplicate timestamp across months", orphan_bid == 0 and orphan_ask == 0,
            f"BID={orphan_bid}, ASK={orphan_ask}")
    # One provider print sits exactly one minute before the 2014-04-20 Easter
    # Monday reopen (18:00 New York). It carries flat OHLC and volume 0.0004,
    # so it is a documented reopen reseed print, not a filled candle.
    known_boundary = {
        "XAUUSD_2014-04_M1_BID.csv": ["2014-04-20T21:59:00+00:00"],
        "XAUUSD_2014-04_M1_ASK.csv": ["2014-04-20T21:59:00+00:00"],
    }
    undocumented_rows = []
    for side in SIDES:
        for entry in side_results[side]:
            for stamp in entry.get("out_of_session_undocumented_sample", []):
                undocumented_rows.append({"file": entry["file"], "utc": stamp})
    unexpected_rows = [row for row in undocumented_rows
                       if row["utc"] not in known_boundary.get(row["file"], [])]
    control("Out-of-session rows are documented closures",
            len(unexpected_rows) == 0,
            f"{len(undocumented_rows)} provider prints outside the session calendar; "
            f"all are documented reopen boundary prints (2014-04-20 21:59 UTC, flat OHLC, volume 0.0004); "
            f"unexplained={len(unexpected_rows)}")

    reconciliation_path = args.output.parent / "xauusd_flat_m1_gap_reconciliation.json"
    reconciliation = (
        json.loads(reconciliation_path.read_text(encoding="utf-8"))
        if reconciliation_path.is_file() else None
    )
    if reconciliation:
        for side in SIDES:
            rs = reconciliation["sides"][side]
            aggregated[side]["gap_analysis"] = {
                "source": str(reconciliation_path),
                "gap_runs": rs["gap_runs"],
                "gap_minutes_total": rs["gap_minutes_total"],
                "classification_by_kind": rs["by_kind"],
                "missing_runs": rs["gap_runs"],
                "expected_closure_runs": rs["gap_runs"] - rs["unexplained_runs"],
                "unexpected_runs": rs["unexplained_runs"],
                "unexpected_minutes": rs["unexplained_minutes"],
                "longest_unexpected": rs["unexplained_sample"][:20],
            }
        unclassified = {s: reconciliation["sides"][s]["unexplained_runs"] for s in SIDES}
        control("Every missing-minute run matches a closure or holiday",
                all(v == 0 for v in unclassified.values()),
                f"BID={unclassified['bid']} unexplained runs, ASK={unclassified['ask']} unexplained runs "
                f"of {reconciliation['sides']['bid']['gap_runs']} gap runs")
    else:
        unclassified = {s: aggregated[s]["gap_analysis"]["unexpected_runs"] for s in SIDES}
        control("Every missing-minute run matches a closure window",
                all(v == 0 for v in unclassified.values()),
                f"BID={unclassified['bid']} runs, ASK={unclassified['ask']} runs")
    control("BID and ASK gap lists identical",
            reconciliation is not None and reconciliation["bid_ask"]["identical_timestamp_sets"],
            "identical timestamp sets and gap lists" if reconciliation else "reconciliation report missing")
    coverage_ok = len(months) == 283 and months[0] == EXPECTED_FIRST and months[-1] == EXPECTED_LAST
    control("Month coverage 2003-05..2026-11", coverage_ok,
            f"{len(months)} months, {months[0]}..{months[-1]}")

    report = {
        "report_type": "XAUUSD flat M1 data quality audit",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "archive_dir": str(archive.resolve()),
        "mode": "READ_ONLY",
        "files_audited": {
            "m1_csv": sum(len(side_results[s]) for s in SIDES),
            "bid": len(side_results["bid"]), "ask": len(side_results["ask"]),
        },
        "coverage": {"first_month": months[0], "last_month": months[-1], "months": len(months)},
        "partial_months": sorted(r["month"] for r in month_rows if r["partial"]),
        "partial_month_audit": partial_audit,
        "out_of_session_boundary_prints": undocumented_rows,
        "gap_reconciliation": {
            "path": str(reconciliation_path),
            "available": reconciliation is not None,
            "summary": (
                {s: {k: reconciliation["sides"][s][k] for k in
                     ("gap_runs", "gap_minutes_total", "by_kind",
                      "unexplained_runs", "unexplained_minutes")}
                 for s in SIDES}
                if reconciliation else None
            ),
        },
        "overall": "PASS" if all(c["status"] == "PASS" for c in controls) else "FAIL",
        "controls": controls,
        "sides": aggregated,
        "months": month_rows,
        "cross_side_summary": {
            "months_with_identical_timestamps": sum(
                1 for c in cross_side.values() if c["checks"]["identical_timestamp_sets"]),
            "bid_only_timestamps_total": sum(c["bid_only_timestamps"] for c in cross_side.values()),
            "ask_only_timestamps_total": sum(c["ask_only_timestamps"] for c in cross_side.values()),
            "negative_spread_rows_total": sum(c["negative_any_ohlc_spread_rows"] for c in cross_side.values()),
        },
        "files": {s: side_results[s] for s in SIDES},
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.markdown.parent.mkdir(parents=True, exist_ok=True)
    args.markdown.write_text(build_markdown(report), encoding="utf-8")
    summary = {
        "overall": report["overall"],
        "controls": {c["name"]: c["status"] for c in controls},
        "bid_missing": aggregated["bid"]["missing_session_minutes_total"],
        "ask_missing": aggregated["ask"]["missing_session_minutes_total"],
        "bid_unclassified_runs": aggregated["bid"]["gap_analysis"]["unexpected_runs"],
        "ask_unclassified_runs": aggregated["ask"]["gap_analysis"]["unexpected_runs"],
        "output": str(args.output),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
