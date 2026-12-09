#!/usr/bin/env python3
"""Build, QC and publish the 12-month XAUUSD session-only research range.

For each calendar month in [start, end):
  * restore the immutable raw Bid/Ask Release (v2 preferred, v1 fallback);
  * if no raw Release exists, extract from Dukascopy, validate, publish and
    re-verify a new immutable raw Release;
  * restore the session-only research Release, or build it from the raw month,
    publish it and re-verify it from GitHub.

After all months pass, the session-only M1 series is joined and resampled to
M1/M5/M15/H1/H4/D1/W1. Every bar carries its source-minute count and an
`is_complete` flag, and a sample is re-aggregated by an independent method.
The yearly bundle is published as a Release and re-downloaded for verification.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import session_open_minute_series  # noqa: E402
from scripts.package_xauusd_month import restore_bundle  # noqa: E402

REPO = os.environ.get("GITHUB_REPOSITORY", "saeid751/xauusd-research-backtest")
RAW = ROOT / "data" / "raw" / "dukascopy"
SESSION = ROOT / "data" / "research" / "session"
PROCESSED = ROOT / "data" / "processed" / "yearly"
REPORTS = ROOT / "reports" / "data_quality"
DIST = ROOT / "dist"
OHLC = ["open", "high", "low", "close"]
TIMEFRAMES = {"M1": None, "M5": "5min", "M15": "15min", "H1": "1h", "H4": "4h", "D1": "1D", "W1": "W-MON"}


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT, check=True, text=True, **kwargs)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def months(start: date, end: date):
    year, month = start.year, start.month
    while date(year, month, 1) < end:
        first = date(year, month, 1)
        nxt = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
        a, b = max(first, start), min(nxt, end)
        if a < b:
            yield a, b
        year, month = nxt.year, nxt.month


def label(a: date) -> str:
    return f"{a.year}-{a.month:02d}"


def release_info(tag: str) -> dict | None:
    result = subprocess.run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"],
                            cwd=ROOT, text=True, capture_output=True)
    if result.returncode != 0:
        if "HTTP 404" in result.stderr or "Not Found" in result.stderr:
            return None
        raise RuntimeError(f"cannot query Release {tag}: {result.stderr.strip()}")
    release = json.loads(result.stdout)
    return None if release.get("draft") else release


def find_release(tags: list[str], asset_names: list[str]) -> tuple[str, str, dict] | None:
    for tag, asset in zip(tags, asset_names):
        release = release_info(tag)
        if release is None:
            continue
        names = [a["name"] for a in release.get("assets", [])]
        if asset not in names:
            print(f"{tag}: Release exists without asset {asset}; trying the next candidate", flush=True)
            continue
        return tag, asset, release
    return None


def download_asset(tag: str, asset: str, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    run(["gh", "release", "download", tag, "--repo", REPO, "--pattern", asset, "--dir", str(destination)])
    path = destination / asset
    if not path.is_file():
        raise RuntimeError(f"asset {asset} was not downloaded")
    return path


def raw_specs(month: str, a: date, b: date):
    base = f"xauusd-data-{month}-{a.isoformat()}-{b.isoformat()}"
    return [f"{base}-v2", f"{base}-v1"], [f"xauusd-{month}-v2.tar.gz", f"xauusd-{month}.tar.gz"]


def session_specs(month: str):
    tags, assets = [], []
    for version in (4, 3, 2, 1):
        suffix = "" if version == 1 else f"-v{version}"
        tags.append(f"xauusd-research-session-{month}{suffix}")
        assets.append(f"xauusd-{month}-session-research{suffix}.tar.gz")
    return tags, assets


def diagnose_month(month: str, a: date, b: date) -> None:
    """Fail with the exact missing provider minutes instead of guessing a closure."""
    expected = session_open_minute_series(pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC"))
    expected_index = expected[expected.astype(bool)].index
    reports = {}
    failed = False
    for side in ("bid", "ask"):
        matches = sorted((RAW / side).glob(f"xauusd-m1-{side}-{month}-*.csv"))
        if len(matches) != 1:
            raise RuntimeError(f"{month} {side}: expected exactly one raw CSV, found {len(matches)}")
        frame = pd.read_csv(matches[0])
        ts = pd.to_datetime(pd.to_numeric(frame["timestamp"]), unit="ms", utc=True)
        present = pd.DatetimeIndex(ts)
        missing = expected_index.difference(present)
        runs = []
        if len(missing):
            failed = True
            start = previous = missing[0]
            for value in missing[1:]:
                if value - previous != pd.Timedelta(minutes=1):
                    runs.append([start.isoformat(), previous.isoformat(),
                                 int((previous - start) / pd.Timedelta(minutes=1)) + 1])
                    start = value
                previous = value
            runs.append([start.isoformat(), previous.isoformat(),
                         int((previous - start) / pd.Timedelta(minutes=1)) + 1])
        reports[side] = {"rows": int(len(frame)), "expected": int(len(expected_index)),
                         "missing_minutes": int(len(missing)), "missing_runs": runs[:20]}
    frame = pd.read_csv(sorted((RAW / "bid").glob(f"xauusd-m1-bid-{month}-*.csv"))[0])
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"]), unit="ms", utc=True)
    outside = ~ts.isin(expected_index)
    flat = frame[OHLC].apply(pd.to_numeric, errors="coerce").nunique(axis=1).eq(1)
    zero_volume = pd.to_numeric(frame["volume"], errors="coerce").eq(0)
    nonflat = int((outside & ~(flat & zero_volume)).sum())
    print(json.dumps({"month": month, "expected_session_minutes": int(len(expected_index)),
                      "sides": reports, "out_of_session_non_flat_rows": nonflat}, indent=2),
          flush=True)
    if failed or nonflat:
        raise RuntimeError(
            f"{month}: the provider calendar does not match the source data "
            f"(missing expected minutes or {nonflat} non-flat out-of-session rows). "
            "Record the documented provider closure; do not relax the gate.")


def diagnose_bundle(bundle: Path, month: str, a: date, b: date, reason: str) -> None:
    """Print the exact missing provider minutes of an archived raw month."""
    expected = session_open_minute_series(pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC"))
    expected_index = expected[expected.astype(bool)].index
    detail = {"month": month, "verification_error": reason,
              "expected_session_minutes": int(len(expected_index)), "sides": {}}
    with tarfile.open(bundle, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or not member.name.endswith(".csv"):
                continue
            stream = archive.extractfile(member)
            assert stream is not None
            frame = pd.read_csv(io.BytesIO(stream.read()))
            ts = pd.to_datetime(pd.to_numeric(frame["timestamp"]), unit="ms", utc=True)
            missing = expected_index.difference(pd.DatetimeIndex(ts))
            runs = []
            if len(missing):
                start = previous = missing[0]
                for value in missing[1:]:
                    if value - previous != pd.Timedelta(minutes=1):
                        runs.append([start.isoformat(), previous.isoformat(),
                                     int((previous - start) / pd.Timedelta(minutes=1)) + 1])
                        start = value
                    previous = value
                runs.append([start.isoformat(), previous.isoformat(),
                             int((previous - start) / pd.Timedelta(minutes=1)) + 1])
            detail["sides"][member.name] = {"rows": int(len(frame)),
                                            "missing_minutes": int(len(missing)),
                                            "missing_runs": runs[:20]}
    print(json.dumps(detail, indent=2), flush=True)


def ensure_raw(month: str, a: date, b: date, workspace: Path) -> dict:
    tags, assets = raw_specs(month, a, b)
    found = find_release(tags, assets)
    if found:
        tag, asset, _ = found
        bundle = download_asset(tag, asset, workspace / "raw")
        entries = []
        with tarfile.open(bundle, "r:gz") as archive:
            for member in archive.getmembers():
                if member.isfile() and member.name.endswith(".csv"):
                    stream = archive.extractfile(member)
                    assert stream is not None
                    entries.append({"member": member.name, "bytes": member.size,
                                    "sha256": sha256_bytes(stream.read())})
        try:
            manifest = restore_bundle(bundle, month, RAW, 10_000)
        except ValueError as exc:
            diagnose_bundle(bundle, month, a, b, str(exc))
            raise
        return {"month": month, "raw_release": tag, "raw_asset": asset,
                "raw_asset_bytes": bundle.stat().st_size,
                "raw_asset_sha256": sha256_file(bundle),
                "bid_sha256": manifest["files"]["bid"]["sha256"],
                "ask_sha256": manifest["files"]["ask"]["sha256"],
                "raw_bid_rows": manifest["files"]["bid"]["rows"],
                "raw_ask_rows": manifest["files"]["ask"]["rows"],
                "raw_status": manifest.get("status"), "source": "restored_existing_release"}
    print(f"{month}: no raw Release; extracting from Dukascopy", flush=True)
    run([sys.executable, "scripts/download_xauusd.py", "--start", a.isoformat(), "--end", b.isoformat(),
         "--sides", "bid", "ask", "--download-only", "--strict"])
    diagnose_month(month, a, b)
    DIST.mkdir(exist_ok=True)
    bundle = DIST / f"xauusd-{month}.tar.gz"
    run([sys.executable, "scripts/package_xauusd_month.py", "--month", month,
         "--raw-root", str(RAW), "--output", str(bundle)])
    tag, asset = tags[1], assets[1]
    run(["gh", "release", "create", tag, "--repo", REPO, str(bundle), "--draft", "--target", os.environ.get("GITHUB_SHA", "HEAD"),
         "--title", f"XAUUSD {month} M1 Bid Ask archive",
         "--notes", "Immutable raw monthly archive created by the yearly research pipeline."])
    run(["gh", "release", "edit", tag, "--repo", REPO, "--draft=false"])
    verify_dir = workspace / "raw-verify"
    published = download_asset(tag, asset, verify_dir)
    run([sys.executable, "scripts/package_xauusd_month.py", "--month", month,
         "--verify-archive", str(published)])
    manifest = restore_bundle(published, month, RAW, 10_000)
    return {"month": month, "raw_release": tag, "raw_asset": asset,
            "raw_asset_bytes": published.stat().st_size,
            "raw_asset_sha256": sha256_file(published),
            "bid_sha256": manifest["files"]["bid"]["sha256"],
            "ask_sha256": manifest["files"]["ask"]["sha256"],
            "raw_bid_rows": manifest["files"]["bid"]["rows"],
            "raw_ask_rows": manifest["files"]["ask"]["rows"],
            "raw_status": manifest.get("status"), "source": "extracted_and_published"}


def extract_session(bundle: Path, month: str) -> dict:
    members = {}
    with tarfile.open(bundle, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile():
                continue
            stream = archive.extractfile(member)
            assert stream is not None
            members[member.name] = stream.read()
    manifest = json.loads(members["manifest.json"])
    payload = {}
    for side in ("bid", "ask"):
        name = manifest["files"][side]["research_file"]
        data = members[f"{side}/{name}"]
        target = SESSION / side / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and sha256_file(target) != sha256_bytes(data):
            raise RuntimeError(f"{month} {side}: existing research file differs from verified bundle")
        target.write_bytes(data)
        payload[side] = target
    return manifest


def next_session_spec(month: str) -> tuple[str, str]:
    highest = 0
    for version in range(1, 10):
        suffix = "" if version == 1 else f"-v{version}"
        if release_info(f"xauusd-research-session-{month}{suffix}") is not None:
            highest = version
    version = highest + 1
    suffix = f"-v{version}"
    return (f"xauusd-research-session-{month}{suffix}",
            f"xauusd-{month}-session-research{suffix}.tar.gz")


def ensure_session(month: str, workspace: Path) -> dict:
    tags, assets = session_specs(month)
    for tag, asset in zip(tags, assets):
        release = release_info(tag)
        if release is None or asset not in [a["name"] for a in release.get("assets", [])]:
            continue
        bundle = download_asset(tag, asset, workspace / "session")
        try:
            run([sys.executable, "scripts/build_xauusd_research_session_dataset.py", "--month", month,
                 "--raw-root", str(RAW), "--verify-archive", str(bundle)])
            manifest = extract_session(bundle, month)
            return {"session_release": tag, "session_asset": asset,
                    "session_asset_bytes": bundle.stat().st_size,
                    "session_asset_sha256": sha256_file(bundle),
                    "expected_session_minutes": manifest["expected_session_minutes"],
                    "bid_rows": manifest["files"]["bid"]["research_rows"],
                    "ask_rows": manifest["files"]["ask"]["research_rows"],
                    "excluded_nonflat_out_of_session": manifest["files"]["bid"]["excluded_nonflat_or_nonzero_volume_rows"],
                    "source": "restored_existing_release"}
        except subprocess.CalledProcessError as exc:
            print(f"{month}: session Release {tag} does not match the current calendar "
                  f"({exc}); trying the next version", flush=True)
    print(f"{month}: building a session dataset from the verified raw month", flush=True)
    DIST.mkdir(exist_ok=True)
    tag, asset = next_session_spec(month)
    bundle = DIST / asset
    report = REPORTS / f"xauusd_{month}_research_session_qc.md"
    run([sys.executable, "scripts/build_xauusd_research_session_dataset.py", "--month", month,
         "--raw-root", str(RAW), "--output", str(bundle), "--report", str(report)])
    run([sys.executable, "scripts/build_xauusd_research_session_dataset.py", "--month", month,
         "--verify-archive", str(bundle)])
    run(["gh", "release", "create", tag, "--repo", REPO, str(bundle), "--draft",
         "--target", os.environ.get("GITHUB_SHA", "HEAD"),
         "--title", f"XAUUSD {month} session-only research dataset",
         "--notes", ("Derived research-only dataset. The raw monthly Release remains immutable. "
                     "All timestamps outside the documented DST-aware XAUUSD session calendar are excluded. "
                     "The manifest records source and derived SHA-256 checksums, expected-session coverage, "
                     "Bid/Ask alignment and QC status.")])
    run(["gh", "release", "edit", tag, "--repo", REPO, "--draft=false"])
    verify_dir = workspace / "session-verify"
    published = download_asset(tag, asset, verify_dir)
    run([sys.executable, "scripts/build_xauusd_research_session_dataset.py", "--month", month,
         "--raw-root", str(RAW), "--verify-archive", str(published)])
    manifest = extract_session(published, month)
    return {"session_release": tag, "session_asset": asset,
            "session_asset_bytes": published.stat().st_size,
            "session_asset_sha256": sha256_file(published),
            "expected_session_minutes": manifest["expected_session_minutes"],
            "bid_rows": manifest["files"]["bid"]["research_rows"],
            "ask_rows": manifest["files"]["ask"]["research_rows"],
            "excluded_nonflat_out_of_session": manifest["files"]["bid"]["excluded_nonflat_or_nonzero_volume_rows"],
            "source": "built_and_published"}


def read_side(side: str) -> pd.DataFrame:
    files = sorted((SESSION / side).glob("*.csv"))
    if not files:
        raise RuntimeError(f"no session-only {side} files were produced")
    frames = []
    for path in files:
        frame = pd.read_csv(path)
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    data = data.drop_duplicates("timestamp", keep="last").set_index("timestamp")
    return data


def resample_bars(data: pd.DataFrame, rule: str | None, expected: pd.Series) -> pd.DataFrame:
    if rule is None:
        bars = data.copy()
        bars["source_m1_count"] = 1
        bars["expected_m1_count"] = expected.reindex(bars.index).fillna(0).astype("int32")
        bars["is_complete"] = bars["expected_m1_count"].eq(1)
        return bars
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    bars = data.resample(rule, label="left", closed="left", origin="start_day").agg(agg)
    bars = bars.dropna(subset=OHLC)
    source_counts = data["close"].resample(rule, label="left", closed="left",
                                           origin="start_day").count()
    expected_counts = expected.resample(rule, label="left", closed="left",
                                        origin="start_day").sum()
    bars["source_m1_count"] = source_counts.reindex(bars.index).fillna(0).astype("int32")
    bars["expected_m1_count"] = expected_counts.reindex(bars.index).fillna(0).astype("int32")
    bars["is_complete"] = ((bars["expected_m1_count"] > 0)
                           & (bars["source_m1_count"] == bars["expected_m1_count"]))
    return bars


def independent_bin(index: pd.DatetimeIndex, timeframe: str) -> pd.DatetimeIndex:
    """Independent binning that does not use pandas resample()."""
    if timeframe in ("M5", "M15", "H1", "H4"):
        minutes = {"M5": 5, "M15": 15, "H1": 60, "H4": 240}[timeframe]
        return index.floor(f"{minutes}min")
    if timeframe == "D1":
        return index.normalize()
    if timeframe == "W1":
        offset = (index.weekday - 0) % 7  # Monday start
        return (index - pd.to_timedelta(offset, unit="D")).normalize()
    raise ValueError(timeframe)


def verify_timeframes(data: pd.DataFrame, bars: pd.DataFrame, timeframe: str, sample: int = 200) -> dict:
    rows = bars.index
    if len(rows) == 0:
        raise RuntimeError(f"{timeframe}: no bars built")
    if timeframe == "M1":
        if not pd.DatetimeIndex(rows).equals(pd.DatetimeIndex(data.index)):
            raise RuntimeError("M1: bar index differs from the session-only source")
        return {"timeframe": "M1", "bars": int(len(rows)), "sampled": int(len(rows)),
                "mismatches": 0, "complete_bars": int(bars["is_complete"].sum()),
                "incomplete_bars": int((~bars["is_complete"]).sum())}
    bins = independent_bin(data.index, timeframe)
    grouped = data.groupby(bins)
    expected_index = pd.DatetimeIndex(grouped.size().index).sort_values()
    if not pd.DatetimeIndex(rows).equals(expected_index):
        raise RuntimeError(f"{timeframe}: bar index differs from the independent aggregation")
    picks = pd.Index(rows).to_series().sample(n=min(sample, len(rows)), random_state=20261209).index
    mismatches = 0
    for ts in picks:
        group = data.loc[bins == ts]
        bar = bars.loc[ts]
        values = (float(group["open"].iloc[0]), float(group["high"].max()),
                  float(group["low"].min()), float(group["close"].iloc[-1]))
        recorded = (float(bar["open"]), float(bar["high"]), float(bar["low"]), float(bar["close"]))
        if values != recorded or round(float(group["volume"].sum()), 6) != round(float(bar["volume"]), 6):
            mismatches += 1
    if mismatches:
        raise RuntimeError(f"{timeframe}: {mismatches} sampled bars failed independent verification")
    return {"timeframe": timeframe, "bars": int(len(rows)),
            "sampled": int(len(picks)), "mismatches": mismatches,
            "complete_bars": int(bars["is_complete"].sum()),
            "incomplete_bars": int((~bars["is_complete"]).sum())}


def build_bundle(manifest: dict, bundle: Path) -> None:
    with tarfile.open(bundle, "w:gz") as archive:
        for path in sorted(PROCESSED.glob("*.parquet")):
            info = tarfile.TarInfo(f"parquet/{path.name}")
            payload = path.read_bytes()
            info.size, info.mtime, info.mode = len(payload), 0, 0o644
            archive.addfile(info, io.BytesIO(payload))
        payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
        info = tarfile.TarInfo("manifest.json")
        info.size, info.mtime, info.mode = len(payload), 0, 0o644
        archive.addfile(info, io.BytesIO(payload))
        for name in (manifest["qc_report_file"], manifest["qc_json_file"]):
            path = ROOT / name
            payload = path.read_bytes()
            info = tarfile.TarInfo(Path(name).name)
            info.size, info.mtime, info.mode = len(payload), 0, 0o644
            archive.addfile(info, io.BytesIO(payload))


def verify_bundle(bundle: Path, manifest: dict) -> dict:
    actual = sha256_file(bundle)
    checked = 0
    with tarfile.open(bundle, "r:gz") as archive:
        names = set()
        for member in archive.getmembers():
            if not member.isfile() or member.name.startswith("/") or ".." in Path(member.name).parts:
                raise RuntimeError(f"unsafe bundle member: {member.name}")
            names.add(member.name)
            if member.name.startswith("parquet/"):
                stream = archive.extractfile(member)
                assert stream is not None
                payload = stream.read()
                record = manifest["timeframes"][Path(member.name).stem]
                if sha256_bytes(payload) != record["sha256"] or len(payload) != record["bytes"]:
                    raise RuntimeError(f"parquet checksum mismatch: {member.name}")
                checked += 1
    if "manifest.json" not in names:
        raise RuntimeError("yearly manifest.json missing from bundle")
    return {"asset_sha256": actual, "parquet_files_verified": checked}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2025-12-01")
    parser.add_argument("--end", default="2026-12-01")
    parser.add_argument("--publish", action="store_true", help="Publish and re-verify the yearly Release")
    args = parser.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    if start.day != 1 or end.day != 1:
        parser.error("--start and --end must be the first day of a month")
    ranges = list(months(start, end))
    if len(ranges) != 12:
        parser.error(f"expected exactly 12 complete months, got {len(ranges)}")

    SESSION.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    DIST.mkdir(exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    lineage = []
    with tempfile.TemporaryDirectory(prefix="xauusd-yearly-") as tmp:
        workspace = Path(tmp)
        for a, b in ranges:
            month = label(a)
            raw = ensure_raw(month, a, b, workspace)
            session = ensure_session(month, workspace)
            expected = int(session_open_minute_series(
                pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC")).sum())
            if session["expected_session_minutes"] != expected:
                raise RuntimeError(f"{month}: session Release expected {session['expected_session_minutes']} "
                                   f"minutes but the current calendar expects {expected}")
            if session["bid_rows"] != expected or session["ask_rows"] != expected:
                raise RuntimeError(f"{month}: research row counts do not match expected session minutes")
            lineage.append({**raw, **session, "calendar_expected_minutes": expected})
            print(f"{month}: raw={raw['source']} session={session['source']} "
                  f"rows={session['bid_rows']}/{session['ask_rows']} expected={expected}", flush=True)

    expected_series = session_open_minute_series(pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC"))
    expected = expected_series[expected_series.astype(bool)].index
    summary = {"start": start.isoformat(), "end_exclusive": end.isoformat(),
               "months": len(lineage), "expected_session_minutes": int(len(expected)),
               "sides": {}, "timeframes": {}, "lineage": lineage}
    frames = {}
    for side in ("bid", "ask"):
        data = read_side(side)
        if not pd.DatetimeIndex(data.index).equals(expected):
            raise RuntimeError(f"{side}: session M1 timestamps do not equal the expected session calendar")
        if data[OHLC].isna().any().any():
            raise RuntimeError(f"{side}: session M1 contains missing prices")
        frames[side] = data
        summary["sides"][side] = {"rows": int(len(data)),
                                  "bytes": int(sum(p.stat().st_size for p in (SESSION / side).glob("*.csv")))}
        for timeframe, rule in TIMEFRAMES.items():
            bars = resample_bars(data, rule, expected_series)
            verification = verify_timeframes(data, bars, timeframe)
            path = PROCESSED / f"xauusd_{side}_{timeframe.lower()}.parquet"
            bars.to_parquet(path, index=True, compression="zstd")
            summary["timeframes"][f"xauusd_{side}_{timeframe.lower()}"] = {
                **verification, "parquet": str(path.relative_to(ROOT)),
                "bytes": path.stat().st_size, "sha256": sha256_file(path),
            }
            print(f"{side} {timeframe}: {verification['bars']} bars, "
                  f"complete={verification['complete_bars']} sample_mismatches=0", flush=True)

    spread = pd.DataFrame({"ask_close": frames["ask"]["close"], "bid_close": frames["bid"]["close"]})
    spread["close_spread"] = spread["ask_close"] - spread["bid_close"]
    summary["bid_ask"] = {"rows": int(len(spread)),
                          "negative_spread_rows": int((spread["close_spread"] < 0).sum()),
                          "median_close_spread": float(spread["close_spread"].median()),
                          "mean_close_spread": float(spread["close_spread"].mean())}
    if summary["bid_ask"]["negative_spread_rows"]:
        raise RuntimeError("negative in-session Bid/Ask spreads found")

    summary.update({
        "dataset_type": "research_session_only_yearly",
        "instrument": "XAUUSD",
        "provider": "Dukascopy via dukascopy-node 1.52.0",
        "timezone": "UTC",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "qc_report_file": f"reports/data_quality/xauusd_year_{start:%Y-%m}_{end:%Y-%m}_qc.md",
        "qc_json_file": f"reports/data_quality/xauusd_year_{start:%Y-%m}_{end:%Y-%m}_qc.json",
        "status": "QC_PASSED",
        "research_eligible": True,
    })
    reasons = sorted({item["raw_release"] for item in lineage})
    summary["raw_releases"] = reasons
    (ROOT / summary["qc_json_file"]).write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    lines = [
        f"# XAUUSD {start.isoformat()} to {end.isoformat()} session-only research QC",
        "",
        "**Disposition:** `QC_PASSED` — 12 complete months, session-only Bid and Ask, "
        "M1-M5-M15-H1-H4-D1-W1, all timeframes independently re-aggregated.",
        "",
        f"- Expected session M1 minutes: {summary['expected_session_minutes']:,}",
        f"- Bid/Ask common rows: {summary['bid_ask']['rows']:,} (100% aligned)",
        f"- Negative in-session spreads: {summary['bid_ask']['negative_spread_rows']}",
        f"- Median / mean in-session spread: {summary['bid_ask']['median_close_spread']:.5f} / "
        f"{summary['bid_ask']['mean_close_spread']:.5f}",
        "",
        "## Months",
        "",
        "| Month | Raw Release | Session Release | Expected minutes | Bid rows | Ask rows |",
        "|---|---|---|---:|---:|---:|",
    ]
    for item in lineage:
        lines.append(f"| {item['month']} | `{item['raw_release']}` | `{item['session_release']}` | "
                     f"{item['calendar_expected_minutes']:,} | {item['bid_rows']:,} | {item['ask_rows']:,} |")
    lines += ["", "## Timeframes (Bid)", "",
              "| Timeframe | Bars | Complete | Incomplete | Sampled cross-check |",
              "|---|---:|---:|---:|---:|"]
    for name, record in summary["timeframes"].items():
        if not name.startswith("xauusd_bid_"):
            continue
        lines.append(f"| {record['timeframe']} | {record['bars']:,} | {record['complete_bars']:,} | "
                     f"{record['incomplete_bars']:,} | {record['sampled']} bars, 0 mismatches |")
    lines += ["", "Ask timeframes carry the same row counts and completeness flags.",
              "", "No forward-fill, no synthetic candles and no source edit occurred. "
              "Every monthly raw archive and every session-only dataset was verified from GitHub.",
              ""]
    (ROOT / summary["qc_report_file"]).write_text("\n".join(lines), encoding="utf-8")

    bundle = DIST / f"xauusd-year-{start:%Y-%m}_{end:%Y-%m}-research.tar.gz"
    summary["bundle_file"] = bundle.name
    summary["bundle_sha256"] = "self-referential-hash-not-stored"
    build_bundle(summary, bundle)
    summary["bundle_bytes"] = bundle.stat().st_size
    summary["bundle_sha256"] = sha256_file(bundle)
    if args.publish:
        tag = f"xauusd-year-{start:%Y-%m}_{end:%Y-%m}-v1"
        existing = release_info(tag)
        if existing is None:
            run(["gh", "release", "create", tag, "--repo", REPO, str(bundle), "--draft",
                 "--target", os.environ.get("GITHUB_SHA", "HEAD"),
                 "--title", f"XAUUSD {start:%Y-%m} to {end:%Y-%m} session-only research dataset",
                 "--notes", ("12-month derived research dataset. Raw monthly Releases remain immutable. "
                             "M1 is session-only; M5-M15-H1-H4-D1-W1 are resampled from M1 with explicit "
                             "source/expected minute counts and completeness flags. The manifest records "
                             "lineage, SHA-256 checksums and QC results.")])
            run(["gh", "release", "edit", tag, "--repo", REPO, "--draft=false"])
        else:
            print(f"Release {tag} already exists; verifying it instead of overwriting", flush=True)
        verify_dir = DIST / "verify"
        verify_dir.mkdir(exist_ok=True)
        published = download_asset(tag, bundle.name, verify_dir)
        verification = verify_bundle(published, summary)
        release = release_info(tag)
        if release is None:
            raise RuntimeError(f"published Release {tag} cannot be read back")
        asset = next((a for a in release.get("assets", []) if a["name"] == bundle.name), None)
        if asset is None:
            raise RuntimeError(f"published asset {bundle.name} is missing from {tag}")
        if asset.get("size") != published.stat().st_size:
            raise RuntimeError("published asset size differs from the re-downloaded file")
        if asset.get("digest") and asset["digest"] != f"sha256:{verification['asset_sha256']}":
            raise RuntimeError("published asset digest differs from the re-downloaded file")
        summary["published_release"] = tag
        summary["published_verification"] = {**verification, "release_asset_size": asset.get("size"),
                                             "release_asset_digest": asset.get("digest")}
        summary["published_asset_bytes"] = published.stat().st_size
        summary["bundle_sha256"] = verification["asset_sha256"]
        summary["bundle_bytes"] = published.stat().st_size
        (ROOT / summary["qc_json_file"]).write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    last_month = (pd.Timestamp(end, tz="UTC") - pd.offsets.MonthBegin(1)).strftime("%Y-%m")
    index = {
        "range_start_utc": start.isoformat(),
        "range_end_exclusive_utc": end.isoformat(),
        "first_month": f"{start:%Y-%m}",
        "last_month": last_month,
        "months": len(lineage),
        "expected_session_minutes": summary["expected_session_minutes"],
        "bid_rows": summary["sides"]["bid"]["rows"],
        "ask_rows": summary["sides"]["ask"]["rows"],
        "timeframes_built": sorted(summary["timeframes"]),
        "qc_status": summary["status"],
        "qc_report": summary["qc_report_file"],
        "qc_json": summary["qc_json_file"],
        "bundle": summary["bundle_file"],
        "bundle_sha256": summary["bundle_sha256"],
        "bundle_bytes": summary["bundle_bytes"],
        "release": summary.get("published_release"),
        "monthly_lineage": [
            {"month": item["month"], "raw_release": item["raw_release"],
             "raw_bid_sha256": item["bid_sha256"], "raw_ask_sha256": item["ask_sha256"],
             "session_release": item["session_release"],
             "session_asset_sha256": item["session_asset_sha256"],
             "rows": item["bid_rows"]} for item in lineage],
    }
    index_path = (ROOT / "data" / "xauusd" / "yearly"
                  / f"{start:%Y-%m}_{last_month}.json")
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], "months": summary["months"],
                      "bundle": bundle.name, "bundle_sha256": summary["bundle_sha256"],
                      "published": summary.get("published_verification")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
