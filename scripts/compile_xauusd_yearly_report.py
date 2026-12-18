#!/usr/bin/env python3
"""Compile per-month XAUUSD yearly workflow summaries into a durable audit report."""
import argparse,json
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    months=["2025-12"]+[f"2026-{m:02d}" for m in range(1,12)]
    records={}
    for month in months:
        matches=list(a.input_dir.rglob(f"{month}.json"))
        if matches:
            try: records[month]=json.loads(matches[0].read_text(encoding="utf-8"))
            except Exception as exc: records[month]={"month":month,"status":"FAIL","error":f"invalid summary: {exc}"}
        else: records[month]={"month":month,"status":"NO_RESULT","error":"No monthly summary artifact was returned."}
    lines=["# XAUUSD one-year extraction and research archive report","",
        "**Period:** 2025-12-01 inclusive to 2026-12-01 exclusive (UTC).","",
        "| Month | Status | Raw release | Research release | Session coverage | Missing M1 | Longest gap |",
        "|---|---|---|---|---:|---:|---:|"]
    for month in months:
        r=records[month]
        lines.append(f"| {month} | {r.get('status')} | {r.get('raw_release_tag','—')} | {r.get('research_release_tag','—')} | {float(r.get('session_coverage',0)):.4%} | {r.get('missing_expected_session_minutes','—')} | {r.get('longest_missing_run_minutes','—')} |")
    passed=sum(r.get("status")=="PASS" for r in records.values())
    lines += ["",f"**Monthly result:** {passed}/12 PASS.","","## Per-month details",""]
    for month in months:
        r=records[month]; lines += [f"### {month}",f"- Status: {r.get('status')}"]
        if r.get("error"): lines.append(f"- Error: {r['error']}")
        for key in ("raw_bundle_sha256","research_bundle_sha256","raw_bid_rows","raw_ask_rows","research_bid_rows","research_ask_rows","negative_in_session_spread_rows"):
            if key in r: lines.append(f"- {key}: {r[key]}")
        lines.append("")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("\n".join(lines),encoding="utf-8")
    print(f"monthly_pass={passed}/12 report={a.output}")
if __name__=="__main__": main()
