#!/usr/bin/env python3
"""Independent read-only audit of published XAUUSD monthly Release assets."""
from __future__ import annotations
import csv, hashlib, io, json, math, os, subprocess, sys, tarfile, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from market_sessions import session_open_minute_series
from market_sessions_official_2026 import session_open_minute_series as official_session_open_minute_series

REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "saeid751/xauusd-research-backtest")
RELEASES = [
 {"month":"2026-03","tag":"xauusd-data-2026-03-2026-03-01-2026-04-01-v1","asset":"xauusd-2026-03.tar.gz","bytes":1076388,"sha256":"67a41210bfa4958271d92850329c3d697ca4cf546ad9549cf007dc56e46697b6","members":{"bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b","cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc"},"rows":38220,"expected_session_minutes":30480,"missing_expected_minutes":0,"out_of_session_rows":7740,"dataset_type":"raw"},
 {"month":"2026-04","tag":"xauusd-data-2026-04-2026-04-01-2026-05-01-v1","asset":"xauusd-2026-04.tar.gz","bytes":978162,"sha256":"a554b55230c1cdfd572c12f36ffd49ed7a42bba1978e51a1e08d71262474a4c8","members":{"d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9","a216519074c2fcd6cb3663ec1adea8031ca2482e8b75f980dcf29065b90795e9"},"rows":35279,"expected_session_minutes":28980,"missing_expected_minutes":1,"out_of_session_rows":6300,"missing_timestamps":["2026-04-02T20:59:00Z"],"dataset_type":"raw"},
 {"month":"2026-05 raw","month_key":"2026-05","tag":"xauusd-data-2026-05-2026-05-01-2026-06-01-v2","asset":"xauusd-2026-05-v2.tar.gz","bytes":971130,"sha256":"43650497443b95df6a7693c12d14080684a03210b3799e614420c332e019db1c","members":{"3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a","692a98a00652feaaa1b76114d56b7ab8b411bdca33890f1106465fd10d5a61f2"},"rows":36540,"expected_session_minutes":28829,"missing_expected_minutes":0,"out_of_session_rows":7711,"dataset_type":"raw"},
 {"month":"2026-05 research v2","month_key":"2026-05","tag":"xauusd-research-session-2026-05-v2","asset":"xauusd-2026-05-session-research-v2.tar.gz","bytes":914716,"sha256":"89657dc20fdc7a5ec0aa99bb0eaba128a64f3feb2002ac26fbe3d4715b754b38","members":{"a99158ef09ce2d402a95158b684379982b326380100ed346053ecb0f9db4d81b","15fc67c15686545cbd4d1abba4260d75edb4f8a9a8b4bd4d23eea789a72991a9"},"rows":28829,"expected_session_minutes":28829,"missing_expected_minutes":0,"out_of_session_rows":0,"dataset_type":"research_session_only"},
]

def run(*args):
    return subprocess.run(args, check=True, text=True, capture_output=True).stdout

def digest(data):
    return hashlib.sha256(data).hexdigest()

def parse_csv(payload, label, expected_rows, month_key):
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig", errors="strict")))
    expected_header = ["timestamp","open","high","low","close","volume"]
    if reader.fieldnames != expected_header:
        raise RuntimeError(f"{label}: CSV header mismatch: {reader.fieldnames}")
    rows, timestamps = [], []
    start = pd.Timestamp(month_key + "-01", tz="UTC")
    year, month = map(int, month_key.split("-"))
    end = pd.Timestamp(datetime(year + (month == 12), (month % 12) + 1, 1, tzinfo=timezone.utc))
    for number, row in enumerate(reader, start=2):
        try:
            timestamp_ms = int(row["timestamp"])
            if timestamp_ms % 60000:
                raise ValueError("timestamp is not aligned to a whole UTC minute")
            minute = timestamp_ms // 60000
            values = tuple(float(row[k]) for k in ("open","high","low","close","volume"))
        except Exception as exc:
            raise RuntimeError(f"{label}: invalid row {number}: {exc}") from exc
        op, hi, lo, cl, vol = values
        if not all(math.isfinite(x) for x in values):
            raise RuntimeError(f"{label}: non-finite numeric value at row {number}")
        if min(op, hi, lo, cl) <= 0 or vol < 0:
            raise RuntimeError(f"{label}: non-positive OHLC or negative volume at row {number}")
        if hi < max(op, cl, lo) or lo > min(op, cl, hi):
            raise RuntimeError(f"{label}: invalid OHLC geometry at row {number}")
        dt = pd.Timestamp(timestamp_ms, unit="ms", tz="UTC")
        if not (start <= dt < end):
            raise RuntimeError(f"{label}: timestamp outside {month_key}: {dt.isoformat()}")
        timestamps.append(minute)
        rows.append((minute, op, hi, lo, cl, vol))
    if len(rows) != expected_rows:
        raise RuntimeError(f"{label}: row count {len(rows)} != expected {expected_rows}")
    if any(b <= a for a,b in zip(timestamps,timestamps[1:])):
        raise RuntimeError(f"{label}: timestamps are not strictly increasing/unique")
    return rows, timestamps

def audit_tar(path, spec):
    hashes, names, manifests, member_info = set(), [], [], {}
    with tarfile.open(path, "r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile() or member.name.startswith("/") or ".." in Path(member.name).parts:
                raise RuntimeError("unsafe/non-file tar member: " + member.name)
            if member.name in names:
                raise RuntimeError("duplicate tar member: " + member.name)
            names.append(member.name)
            stream = tar.extractfile(member)
            if stream is None:
                raise RuntimeError("unreadable tar member: " + member.name)
            payload = stream.read()
            member_hash = digest(payload)
            hashes.add(member_hash)
            member_info[member.name] = {"bytes":len(payload),"sha256":member_hash,"payload":payload}
            if Path(member.name).name == "manifest.json":
                manifests.append(json.loads(payload.decode("utf-8")))
    missing = spec["members"] - hashes
    if missing:
        raise RuntimeError("CSV payload hashes missing from archive: " + repr(sorted(missing)))
    if len(manifests) != 1:
        raise RuntimeError(f"expected exactly one manifest.json, found {len(manifests)}")
    csv_members = [n for n in names if n.lower().endswith(".csv")]
    if len(csv_members) != 2:
        raise RuntimeError(f"expected exactly two CSV files, found {csv_members}")
    bid_names = [n for n in csv_members if "/bid/" in "/" + n.lower() or Path(n).name.startswith("xauusd-m1-bid-")]
    ask_names = [n for n in csv_members if "/ask/" in "/" + n.lower() or Path(n).name.startswith("xauusd-m1-ask-")]
    if len(bid_names)!=1 or len(ask_names)!=1:
        raise RuntimeError(f"cannot unambiguously identify Bid/Ask CSVs: {csv_members}")
    month_key = spec.get("month_key",spec["month"])
    bid, bid_ts = parse_csv(member_info[bid_names[0]]["payload"], "Bid", spec["rows"], month_key)
    ask, ask_ts = parse_csv(member_info[ask_names[0]]["payload"], "Ask", spec["rows"], month_key)
    if bid_ts != ask_ts:
        raise RuntimeError("Bid/Ask timestamp arrays differ")
    negative_spread = sum(1 for b,a in zip(bid,ask) if a[4] < b[4])
    if negative_spread:
        raise RuntimeError(f"negative Ask-Bid close spread rows: {negative_spread}")

    year, month = map(int, month_key.split("-"))
    start = pd.Timestamp(datetime(year,month,1,tzinfo=timezone.utc))
    end = pd.Timestamp(datetime(year + (month==12),(month%12)+1,1,tzinfo=timezone.utc))
    calendar = official_session_open_minute_series if month_key == "2026-05" else session_open_minute_series
    expected_slots = calendar(start,end)
    expected_index = expected_slots.index[expected_slots.astype(bool)]
    expected_minutes = {int(ts.value // 60_000_000_000) for ts in expected_index}
    observed_minutes = set(bid_ts)
    observed_session = observed_minutes & expected_minutes
    missing_minutes = expected_minutes - observed_minutes
    out_of_session = observed_minutes - expected_minutes
    if len(expected_minutes) != spec["expected_session_minutes"]:
        raise RuntimeError(f"calendar expected {len(expected_minutes)} minutes, pinned {spec['expected_session_minutes']}")
    if len(missing_minutes) != spec["missing_expected_minutes"]:
        raise RuntimeError(f"missing expected session minutes {len(missing_minutes)}, pinned {spec['missing_expected_minutes']}")
    if len(out_of_session) != spec["out_of_session_rows"]:
        raise RuntimeError(f"out-of-session row count {len(out_of_session)}, pinned {spec['out_of_session_rows']}")
    if spec.get("missing_timestamps"):
        missing_iso = sorted(pd.Timestamp(m*60000,unit="ms",tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for m in missing_minutes)
        if missing_iso != sorted(spec["missing_timestamps"]):
            raise RuntimeError(f"missing timestamps {missing_iso} != documented {spec['missing_timestamps']}")
    # Raw archives may include only flat, zero-volume bars outside the research session.
    for side, rows in (("Bid",bid),("Ask",ask)):
        bad_out = [(r[0],r[1:]) for r in rows if r[0] in out_of_session and not (r[1]==r[2]==r[3]==r[4] and r[5]==0)]
        if bad_out:
            raise RuntimeError(f"{side}: {len(bad_out)} out-of-session rows are not flat zero-volume")
    if spec["dataset_type"] == "research_session_only" and out_of_session:
        raise RuntimeError("research-only archive contains out-of-session rows")

    manifest = manifests[0]
    if manifest.get("instrument") != "XAUUSD" or manifest.get("timeframe") != "M1":
        raise RuntimeError("manifest instrument/timeframe mismatch")
    if manifest.get("month") != month_key:
        raise RuntimeError(f"manifest month mismatch: {manifest.get('month')} != {month_key}")
    files = manifest.get("files", {})
    if spec["dataset_type"] == "research_session_only":
        if manifest.get("dataset_type") != "research_session_only" or manifest.get("research_eligible") is not True or manifest.get("status") != "QC_PASSED":
            raise RuntimeError("May research manifest is not explicitly QC_PASSED and research_eligible")
        for side, rows, name in (("bid",bid,bid_names[0]),("ask",ask,ask_names[0])):
            payload = member_info[name]["payload"]
            meta = files.get(side,{})
            if meta.get("research_sha256") != digest(payload) or meta.get("research_rows") != len(rows) or meta.get("research_bytes") != len(payload):
                raise RuntimeError(f"manifest {side} research lineage mismatch")
        if (manifest.get("expected_session_minutes") != spec["expected_session_minutes"]
                or manifest.get("bid_ask_common_timestamps") != spec["expected_session_minutes"]
                or manifest.get("bid_ask_timestamp_match_ratio") != 1
                or manifest.get("negative_in_session_spread_rows") != 0):
            raise RuntimeError("May research manifest session/alignment totals mismatch: "
                               + json.dumps({k:manifest.get(k) for k in (
                                   "expected_session_minutes","bid_ask_common_timestamps",
                                   "bid_ask_timestamp_match_ratio","negative_in_session_spread_rows")}))
    else:
        if manifest.get("status") != "QC_PASSED":
            raise RuntimeError("raw archive manifest is not QC_PASSED")
        for side, rows, name in (("bid",bid,bid_names[0]),("ask",ask,ask_names[0])):
            payload = member_info[name]["payload"]
            meta = files.get(side,{})
            if meta.get("sha256") != digest(payload) or meta.get("rows") != len(rows) or meta.get("bytes") != len(payload):
                raise RuntimeError(f"manifest {side} raw file lineage mismatch")
            for key, expected in (("expected_open_minutes",spec["expected_session_minutes"]),
                                  ("missing_expected_open_minutes",spec["missing_expected_minutes"]),
                                  ("out_of_session_rows",spec["out_of_session_rows"]),
                                  ("out_of_session_flat_zero_volume_rows",spec["out_of_session_rows"])):
                if meta.get(key) != expected:
                    raise RuntimeError(f"manifest {side} {key}={meta.get(key)} != independently calculated {expected}")
        pair = manifest.get("bid_ask",{})
        if pair.get("common_timestamps") != len(bid_ts) or pair.get("negative_spread_rows") != 0 or pair.get("timestamp_match_ratio") != 1:
            raise RuntimeError("raw manifest Bid/Ask alignment/spread metadata mismatch")

    return {
      "members":[{"name":n,"bytes":member_info[n]["bytes"],"sha256":member_info[n]["sha256"]} for n in names],
      "manifest":manifest,
      "rows_per_side":len(bid),
      "bid_ask_timestamp_alignment":"100%",
      "negative_spread_rows":negative_spread,
      "expected_session_minutes":len(expected_minutes),
      "observed_session_rows":len(observed_session),
      "missing_expected_session_minutes":len(missing_minutes),
      "out_of_session_rows":len(out_of_session),
      "out_of_session_nonflat_or_nonzero_volume_rows":0,
      "status":"PASS"
    }

def audit_release(spec, dest):
    release = json.loads(run("gh","api",f"repos/{REPOSITORY}/releases/tags/{spec['tag']}"))
    if release.get("draft") or release.get("prerelease"):
        raise RuntimeError(spec["tag"] + ": release is draft/prerelease")
    assets = [a for a in release.get("assets",[]) if a.get("name")==spec["asset"]]
    if len(assets)!=1:
        raise RuntimeError(spec["tag"] + ": expected exactly one named asset")
    asset = assets[0]
    if asset.get("size") != spec["bytes"]:
        raise RuntimeError(spec["tag"] + ": GitHub asset size mismatch")
    api_digest = asset.get("digest")
    if api_digest and api_digest != "sha256:" + spec["sha256"]:
        raise RuntimeError(spec["tag"] + ": GitHub API digest mismatch: " + str(api_digest))
    dest.mkdir(parents=True, exist_ok=True)
    run("gh","release","download",spec["tag"],"--repo",REPOSITORY,"--pattern",spec["asset"],"--dir",str(dest))
    path = dest/spec["asset"]
    payload = path.read_bytes()
    actual = digest(payload)
    if len(payload)!=spec["bytes"] or actual!=spec["sha256"]:
        raise RuntimeError(spec["tag"] + ": downloaded asset bytes/SHA mismatch")
    return {"month":spec["month"],"tag":spec["tag"],"asset":spec["asset"],"bytes":len(payload),"sha256":actual,"status":"PASS","content_audit":audit_tar(path,spec)}

def main():
    results=[]
    with tempfile.TemporaryDirectory(prefix="xauusd-release-audit-") as tmp:
        for i,spec in enumerate(RELEASES):
            results.append(audit_release(spec,Path(tmp)/str(i)))
    report={"repository":REPOSITORY,"audit":"published March-May 2026 Release assets; archive, CSV, calendar, OHLC, Bid/Ask and manifest verification","release_count":len(results),"status":"PASS","results":results}
    rendered=json.dumps(report,indent=2,ensure_ascii=False)
    print(rendered)
    summary=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f:
            f.write("# XAUUSD March-May 2026 final content audit\n\n")
            f.write("| Dataset | Rows/side | Expected session | Observed session | Missing | Out-of-session | Result |\n|---|---:|---:|---:|---:|---:|---|\n")
            for x in results:
                c=x["content_audit"]
                f.write(f"| {x['month']} | {c['rows_per_side']:,} | {c['expected_session_minutes']:,} | {c['observed_session_rows']:,} | {c['missing_expected_session_minutes']} | {c['out_of_session_rows']:,} | {x['status']} |\n")
            f.write("\nApril has one documented missing expected minute (2026-04-02 20:59 UTC); it is reported, not filled. All out-of-session raw rows are flat with zero volume. May raw remains raw/review-required; May research v2 is the eligible dataset.\n")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
