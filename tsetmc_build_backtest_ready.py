#!/usr/bin/env python3
"""Build a survivorship-aware, corporate-action-adjusted daily equity dataset.

This script refuses to run unless extraction coverage, per-file integrity,
market-calendar crosscheck, and price-adjustment validation have passed.
Raw archive files are read-only and never changed.
"""
from __future__ import annotations
import argparse, collections, gzip, hashlib, json, math, re
from pathlib import Path
from datetime import date
import pandas as pd
import tsetmc_market_archive as archive
from tsetmc_archive_integrity_audit import load_audited_dates

EQUITY_MARKETS={"IRO1":"TSE","IRO3":"IFB","IRO5":"IFB_SME","IRO7":"IFB_BASE"}
KNOWN_NON_EQUITY_IRO_PREFIXES={"IRO9"}
NUMERIC=("priceFirst","priceMax","priceMin","priceYesterday","pClosing","pDrCotVal","qTotTran5J","qTotCap","zTotTran")

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def share_change_gate_passes(share_check:dict)->bool:
    """Validate the actual report schema emitted by corporate_action_check."""
    sampled=share_check.get("unique_events_sampled",share_check.get("unique_events",0))
    return bool(sampled) and bool(share_check.get("matched_within_1pct")) and (
        share_check.get("match_rate") is not None
    ) and int(share_check.get("unmatched",0))==0

def require_preconditions(manifest:Path,audit_path:Path)->dict:
    recon_path=Path("reports/tsetmc_archive_reconciliation.json")
    cal_path=Path("reports/tsetmc_market_calendar_validation.json")
    corp_path=Path("reports/tsetmc_corporate_action_check.json")
    for p in (recon_path,cal_path,corp_path):
        if not p.is_file(): raise RuntimeError(f"required QA report missing: {p}")
    recon=json.loads(recon_path.read_text(encoding="utf-8"))
    cal=json.loads(cal_path.read_text(encoding="utf-8"))
    corp=json.loads(corp_path.read_text(encoding="utf-8"))
    if recon.get("manifest_coverage_status")!="PASS": raise RuntimeError("archive reconciliation is not PASS")
    if recon.get("raw_inventory",{}).get("orphan_files_not_referenced_by_latest_manifest")!=0:
        raise RuntimeError("unreferenced raw files exist; inspect before dataset build")
    if cal.get("crosscheck",{}).get("index_open_dates_missing_daily_archive_PASS")!=0:
        raise RuntimeError("index-open dates are missing from the daily archive")
    if cal.get("crosscheck",{}).get("NO_DATA_on_index_open_dates")!=0:
        raise RuntimeError("NO_DATA conflicts with official TSE/IFB index sessions")
    if not corp.get("all_ratios_match"):
        raise RuntimeError("corporate-action adjustment factor has not been validated against PriceAdjustList")
    share_check=corp.get("share_change_validation",{})
    if not share_change_gate_passes(share_check):
        raise RuntimeError("share-change crosscheck has no confirmed matches or has mismatches; review before adjusted dataset build")
    latest=archive.load_latest_manifest_entries(manifest)
    terminal={k:v for k,v in latest.items() if v.get("status") in {"PASS","NO_DATA"} and v.get("raw_path")}
    audited=load_audited_dates(audit_path,latest)
    missing_audits=sorted(set(terminal)-audited)
    if missing_audits: raise RuntimeError(f"{len(missing_audits)} terminal dates lack PASS integrity read-back")
    return {"reconciliation":recon,"calendar":cal,"corporate_actions":corp,
            "terminal_dates":len(terminal),"audited_dates":len(audited)}

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default="data/raw/tsetmc_market_daily")
    ap.add_argument("--manifest",default="data/manifests/tsetmc_daily_manifest.jsonl")
    ap.add_argument("--audit-manifest",default="data/manifests/tsetmc_integrity_audit.jsonl")
    ap.add_argument("--output-root",default="data/derived/backtest_ready")
    args=ap.parse_args()
    root=Path(args.root); manifest=Path(args.manifest); audit_path=Path(args.audit_manifest)
    gates=require_preconditions(manifest,audit_path)
    output=Path(args.output_root)
    building=output.with_name(output.name+".building")
    if output.exists() or building.exists():
        raise RuntimeError(f"refusing to overwrite existing output/build directory: {output} / {building}")
    building.mkdir(parents=True)
    latest=archive.load_latest_manifest_entries(manifest)
    passed=[(k,v) for k,v in sorted(latest.items()) if v.get("status")=="PASS" and v.get("raw_path")]
    states={}
    master={}
    counters=collections.Counter()
    year_rows=[]
    current_year=None
    data_files=[]

    def flush_year(year,records):
        if not records: return
        frame=pd.DataFrame.from_records(records)
        if parquet_available:
            target=building/"daily_equity_bars"/f"year={year}"/"part-00000.parquet"
            target.parent.mkdir(parents=True,exist_ok=True)
            frame.to_parquet(target,index=False,compression="zstd")
            fmt="parquet"
        else:
            target=building/"daily_equity_bars"/f"year={year}"/"part-00000.csv.gz"
            target.parent.mkdir(parents=True,exist_ok=True)
            frame.to_csv(target,index=False,compression="gzip")
            fmt="csv.gz"
        data_files.append({"path":str(target.relative_to(building)),"format":fmt,
                           "rows":len(frame),"bytes":target.stat().st_size,"sha256":sha(target)})
        print(json.dumps({"year_written":year,"rows":len(frame),"format":fmt,
                          "bytes":target.stat().st_size},ensure_ascii=False),flush=True)

    try:
        try:
            import pyarrow  # noqa: F401
            parquet_available=True
            parquet_version=pyarrow.__version__
        except Exception:
            parquet_available=False
            parquet_version=None

        for day_key,item in passed:
            raw_path=Path(item["raw_path"])
            if not raw_path.is_file(): raise RuntimeError(f"raw file missing after audit: {raw_path}")
            raw=gzip.decompress(raw_path.read_bytes())
            rows=archive.parse_list_response(raw,archive.DAILY_MEMBER)
            year=int(day_key[:4])
            if current_year is None: current_year=year
            if year!=current_year:
                flush_year(current_year,year_rows); year_rows=[]; current_year=year
            seen=set()
            seen_codes=set()
            for row in rows:
                instrument_id=str(row.get("instrumentID",""))
                if not re.fullmatch(r"[A-Z0-9]{12}",instrument_id):
                    raise RuntimeError(f"invalid instrumentID format on {day_key}: {instrument_id!r}")
                prefix=instrument_id[:4]
                if prefix.startswith("IRO") and prefix not in EQUITY_MARKETS and prefix not in KNOWN_NON_EQUITY_IRO_PREFIXES:
                    counters[f"unclassified_IRO_prefix_{prefix}"]+=1
                    continue
                if prefix not in EQUITY_MARKETS or not instrument_id.endswith("0001"):
                    counters["excluded_non_common_equity_rows"]+=1
                    continue
                code=str(row.get("insCode",""))
                if not code.isdigit(): counters["invalid_insCode"]+=1; continue
                if instrument_id in seen:
                    raise RuntimeError(f"duplicate instrumentID {instrument_id} on {day_key}")
                if code in seen_codes:
                    raise RuntimeError(f"duplicate insCode {code} on {day_key}")
                seen.add(instrument_id)
                seen_codes.add(code)
                if str(row.get("dEven","0")) not in {"0",day_key}:
                    raise RuntimeError(f"row date mismatch {instrument_id} {day_key} {row.get('dEven')}")
                values={}
                for field in NUMERIC:
                    try: value=float(row[field])
                    except Exception: raise RuntimeError(f"bad numeric {field} for {instrument_id} on {day_key}")
                    if not math.isfinite(value): raise RuntimeError(f"non-finite {field} for {instrument_id} on {day_key}")
                    values[field]=value
                if min(values["priceFirst"],values["priceMax"],values["priceMin"],values["priceYesterday"],
                       values["pClosing"],values["pDrCotVal"],values["qTotTran5J"],values["qTotCap"],values["zTotTran"])<0:
                    raise RuntimeError(f"negative numeric fields for {instrument_id} on {day_key}")
                if not values["zTotTran"].is_integer() or not values["qTotTran5J"].is_integer():
                    raise RuntimeError(f"non-integer trade count/volume for {instrument_id} on {day_key}")
                if (values["zTotTran"]>0 and (values["qTotTran5J"]<=0 or values["qTotCap"]<=0)) or (
                    values["zTotTran"]==0 and (values["qTotTran5J"]>0 or values["qTotCap"]>0)
                ):
                    raise RuntimeError(f"inconsistent activity fields for {instrument_id} on {day_key}")
                close=values["pClosing"]
                if close<=0:
                    counters["excluded_nonpositive_close"]+=1
                    continue
                trades=values["zTotTran"]
                tradable=trades>0 and values["qTotTran5J"]>0 and values["qTotCap"]>0
                session_weekday=date.fromisoformat(f"{day_key[:4]}-{day_key[4:6]}-{day_key[6:]}").weekday()
                standard_equity_weekday=session_weekday not in (3,4)  # Thu/Fri closed
                if tradable and not standard_equity_weekday:
                    counters["trades_on_thursday_or_friday"]+=1
                o,h,l=values["priceFirst"],values["priceMax"],values["priceMin"]
                close_outside_range=False
                open_valid=bool(tradable and o>0)
                if tradable:
                    if min(h,l)<=0 or h<l:
                        counters["invalid_traded_range"]+=1
                        raise RuntimeError(f"invalid traded high/low for {instrument_id} on {day_key}: H/L={h,l}")
                    if o>0 and not (l<=o<=h):
                        counters["invalid_traded_open"]+=1
                        raise RuntimeError(f"positive open outside traded range for {instrument_id} on {day_key}: O/H/L={o,h,l}")
                    if values["pDrCotVal"]<=0 or not (l<=values["pDrCotVal"]<=h):
                        counters["invalid_last_trade_price"]+=1
                        raise RuntimeError(f"last trade price outside traded range for {instrument_id} on {day_key}")
                    close_outside_range=not (l<=close<=h)
                    if close_outside_range:
                        counters["official_close_outside_trade_range"]+=1
                    if not open_valid:
                        counters["zero_open_with_trades"]+=1
                state=states.setdefault(instrument_id,{"prev_close_raw":None,"factor":1.0,"prev_adj_close":None})
                prev_raw=state["prev_close_raw"]
                prev_yesterday=values["priceYesterday"]
                if prev_raw and prev_yesterday>0:
                    ratio=prev_raw/prev_yesterday
                    if not math.isfinite(ratio) or ratio<=0 or ratio<0.01 or ratio>100:
                        raise RuntimeError(f"suspicious corporate-action ratio {ratio} for {instrument_id} on {day_key}")
                    if abs(ratio-1.0)>1e-4:
                        state["factor"]*=ratio
                        counters["adjustment_factor_changes"]+=1
                factor=state["factor"]
                if not math.isfinite(factor) or factor<=0: raise RuntimeError(f"invalid cumulative adjustment factor {instrument_id}")
                adj_close=close*factor
                ret=(adj_close/state["prev_adj_close"]-1.0) if state["prev_adj_close"] else None
                adj_open=o*factor if tradable else None
                adj_high=h*factor if tradable else None
                adj_low=l*factor if tradable else None
                record={
                  "date":day_key,"weekday":session_weekday,"standard_equity_weekday":standard_equity_weekday,
                  "instrumentID":instrument_id,"insCode":code,
                  "symbol":str(row.get("lVal18AFC") or ""),"name":str(row.get("lVal30") or ""),
                  "market":EQUITY_MARKETS[prefix],"open_raw":o if tradable else None,
                  "high_raw":h if tradable else None,"low_raw":l if tradable else None,
                  "close_raw":close,"priceYesterday":prev_yesterday,
                  "open_valid":bool(open_valid),"official_close_outside_trade_range":bool(close_outside_range),
                  "last_raw":values["pDrCotVal"],"volume":values["qTotTran5J"],
                  "value":values["qTotCap"],"trades":int(trades),"tradable":bool(tradable),
                  "adjustment_factor":factor,"open":adj_open,"high":adj_high,"low":adj_low,
                  "close":adj_close,"return":ret
                }
                year_rows.append(record)
                state["prev_close_raw"]=close
                state["prev_adj_close"]=adj_close
                counters["equity_rows"]+=1
                if tradable: counters["tradable_rows"]+=1
                m=master.setdefault(instrument_id,{"instrumentID":instrument_id,"market":EQUITY_MARKETS[prefix],
                    "first_date":day_key,"last_date":day_key,"symbols":set(),"names":set(),"insCodes":set(),
                    "rows":0,"tradable_days":0,"max_observation_gap_days":0,"gaps_over_7_days":0})
                previous_day=date.fromisoformat(f"{m['last_date'][:4]}-{m['last_date'][4:6]}-{m['last_date'][6:]}")
                current_day=date.fromisoformat(f"{day_key[:4]}-{day_key[4:6]}-{day_key[6:]}")
                gap_days=(current_day-previous_day).days
                if gap_days>1:
                    m["max_observation_gap_days"]=max(m["max_observation_gap_days"],gap_days)
                    if gap_days>7: m["gaps_over_7_days"]+=1
                m["first_date"]=min(m["first_date"],day_key);m["last_date"]=max(m["last_date"],day_key)
                if row.get("lVal18AFC"):m["symbols"].add(str(row["lVal18AFC"]))
                if row.get("lVal30"):m["names"].add(str(row["lVal30"]))
                m["insCodes"].add(code);m["rows"]+=1;m["tradable_days"]+=int(tradable)
        flush_year(current_year,year_rows)
        if counters["trades_on_thursday_or_friday"]:
            raise RuntimeError(f"tradable common-equity rows found on Thursday/Friday: {counters['trades_on_thursday_or_friday']}")
        unknown_prefixes={k:v for k,v in counters.items() if k.startswith("unclassified_IRO_prefix_")}
        if unknown_prefixes:
            raise RuntimeError(f"unclassified IRO market prefixes require identity review: {unknown_prefixes}")

        for item in data_files:
            data_path=building/item["path"]
            if item["format"]=="parquet":
                check_frame=pd.read_parquet(data_path,columns=["date","instrumentID"])
            else:
                check_frame=pd.read_csv(data_path,compression="gzip",usecols=["date","instrumentID"])
            if len(check_frame)!=item["rows"]:
                raise RuntimeError(f"dataset read-back row count mismatch: {data_path}")
            if sha(data_path)!=item["sha256"]:
                raise RuntimeError(f"dataset read-back SHA256 mismatch: {data_path}")
            del check_frame

        master_path=building/"instrument_master.jsonl"
        with master_path.open("x",encoding="utf-8") as f:
            for key in sorted(master):
                m=master[key]
                for field in ("symbols","names","insCodes"):m[field]=sorted(m[field])
                f.write(json.dumps(m,ensure_ascii=False)+"\n")
        if not master: raise RuntimeError("no common-equity instruments matched the universe filter")
        equity_first=min(m["first_date"] for m in master.values())
        equity_last=max(m["last_date"] for m in master.values())
        master_readback=sum(1 for line in master_path.open("r",encoding="utf-8") if line.strip())
        if master_readback!=len(master): raise RuntimeError("instrument master read-back row count mismatch")
        master_info={"path":str(master_path.relative_to(building)),"rows":master_readback,
                     "bytes":master_path.stat().st_size,"sha256":sha(master_path)}
        metadata={
          "dataset":"TSETMC historical daily common-equity bars",
          "status":"READY_FOR_BACKTEST",
          "source":"TSETMC daily all-instrument archive; original raw files preserved",
          "universe_filter":{"instrumentID_prefix_market_map":EQUITY_MARKETS,"instrumentID_suffix":"0001",
                             "scope":"common equity only; rights, ETFs, bonds, options and other instruments excluded"},
          "price_adjustment":"forward-adjusted OHLC using previous raw pClosing / current priceYesterday; enabled only after sampled PriceAdjustList and share-change event crosschecks pass; not certified as a complete total-return series",
          "price_unit":"TSETMC source price units; retain as delivered, do not assume Toman conversion",
          "date_range":{"first_equity_observation":equity_first,"last_equity_observation":equity_last,
                        "source_archive_first":min(k for k,_ in passed),"source_archive_last":max(k for k,_ in passed)},
          "gates":gates,"counts":dict(counters),"instrument_master":master_info,
          "data_files":data_files,"storage_format":"parquet" if parquet_available else "csv.gz",
          "pyarrow_version":parquet_version,"raw_files_modified":0
        }
        meta=building/"dataset_manifest.json"
        meta.write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        readback=json.loads(meta.read_text(encoding="utf-8"))
        if readback.get("status")!="READY_FOR_BACKTEST" or not data_files:
            raise RuntimeError("dataset manifest read-back failed")
        (building/"STATUS.txt").write_text(
          "READY_FOR_BACKTEST\n"
          "Raw archive and audit gates passed. Dataset includes point-in-time daily common-equity observations, "
          "raw and adjusted OHLC, volume, value, trades, and tradability flags. Strategy backtests still require "
          "transaction costs, execution rules, delisting-aware portfolio accounting, and out-of-sample controls.\n",
          encoding="utf-8")
        (building/"README.md").write_text(
          "# TSETMC Daily Common-Equity Backtest Dataset\n\n"
          "- Source: TSETMC daily all-instrument archive; original compressed JSON files remain unchanged.\n"
          "- Universe: instrumentID prefixes IRO1/IRO3/IRO5/IRO7 and suffix 0001 (ordinary shares only).\n"
          "- Excluded: rights, ETFs, bonds, options, commodities and other non-common-equity instruments.\n"
          "- Fields: raw OHLC/last/previous close, adjusted OHLC, volume, traded value, trades, tradable flag, "
          "open-valid flag and official-close-outside-trade-range flag.\n"
          "- Zero open with positive trades is preserved and flagged; no price is imputed.\n"
          "- Official closing price can lie outside intraday traded high/low; it is preserved and flagged.\n"
          "- Adjustment uses a forward chain from previous raw close / current priceYesterday and is cross-checked "
          "against sampled PriceAdjustList and share-change events; it is not certified as a complete total-return series.\n"
          "- Prices remain in the provider's source units; do not assume Toman conversion.\n"
          "- Delisted instruments are retained, but portfolio liquidation/cash treatment must be modeled in the backtest.\n"
          "- Transaction costs, slippage, liquidity, suspensions, and point-in-time universe controls remain backtest-engine responsibilities.\n",
          encoding="utf-8")
        building.replace(output)
        print(json.dumps({"dataset_status":"READY_FOR_BACKTEST_DATA_ENGINEERING",
                          "output_root":str(output),"metadata":str(output/"dataset_manifest.json"),
                          "instruments":len(master),"files":len(data_files),"counts":dict(counters),
                          "raw_files_modified":0},ensure_ascii=False,indent=2),flush=True)
    except Exception:
        print(f"INCOMPLETE_BUILD_PRESERVED_AT {building}",flush=True)
        raise
    return 0

if __name__=="__main__": raise SystemExit(main())
