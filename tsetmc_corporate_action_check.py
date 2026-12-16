#!/usr/bin/env python3
"""Verify whether daily priceYesterday embeds corporate-action adjustment factors."""
from __future__ import annotations
import argparse, gzip, hashlib, json, math
from pathlib import Path
from datetime import date, timedelta
import tsetmc_market_archive as archive


def find_row(root:Path, ins_code:str, day_key:str, lookback:int=10):
    d=date.fromisoformat(f"{day_key[:4]}-{day_key[4:6]}-{day_key[6:]}")
    for offset in range(lookback+1):
        current=d-timedelta(days=offset)
        key=current.strftime("%Y%m%d")
        path=root/str(current.year)/f"{key}.json.gz"
        if not path.is_file(): continue
        try:
            rows=archive.parse_list_response(gzip.decompress(path.read_bytes()),archive.DAILY_MEMBER)
        except Exception:
            continue
        for row in rows:
            if str(row.get("insCode"))==ins_code:
                return key,row
    return None,None

def find_event_pair(root:Path, ins_code:str, event_key:str, forward_days:int=30):
    event_date=date.fromisoformat(f"{event_key[:4]}-{event_key[4:6]}-{event_key[6:]}")
    current_key=current_row=previous_key=previous_row=None
    for offset in range(forward_days+1):
        day=event_date+timedelta(days=offset)
        key=day.strftime("%Y%m%d")
        path=root/str(day.year)/f"{key}.json.gz"
        if not path.is_file(): continue
        rows=archive.parse_list_response(gzip.decompress(path.read_bytes()),archive.DAILY_MEMBER)
        current_row=next((x for x in rows if str(x.get("insCode"))==ins_code),None)
        if current_row:
            current_key=key
            break
    if not current_row: return None
    for offset in range(1,31):
        day=event_date-timedelta(days=offset)
        key=day.strftime("%Y%m%d")
        path=root/str(day.year)/f"{key}.json.gz"
        if not path.is_file(): continue
        rows=archive.parse_list_response(gzip.decompress(path.read_bytes()),archive.DAILY_MEMBER)
        previous_row=next((x for x in rows if str(x.get("insCode"))==ins_code),None)
        if previous_row:
            previous_key=key
            break
    observed=None
    if previous_row and float(previous_row.get("pClosing") or 0)>0 and float(current_row.get("priceYesterday") or 0)>0:
        observed=float(previous_row["pClosing"])/float(current_row["priceYesterday"])
    return {"event_bar_date":current_key,"previous_bar_date":previous_key,
            "previous_pClosing":previous_row.get("pClosing") if previous_row else None,
            "event_priceYesterday":current_row.get("priceYesterday"),"observed_ratio":observed}

def select_market_samples(root:Path)->dict[str,str]:
    selected={}
    prefixes={"IRO3","IRO5","IRO7"}
    paths=sorted(root.glob("*/*.json.gz"),reverse=True)[:45]
    for path in paths:
        try:
            rows=archive.parse_list_response(gzip.decompress(path.read_bytes()),archive.DAILY_MEMBER)
        except Exception:
            continue
        for row in rows:
            iid=str(row.get("instrumentID",""))
            prefix=iid[:4]
            if prefix not in prefixes or not iid.endswith("0001"): continue
            if float(row.get("zTotTran") or 0)<=0: continue
            code=str(row.get("insCode",""))
            if code.isdigit(): selected.setdefault(prefix,code)
        if prefixes.issubset(selected): break
    return selected

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default="data/raw/tsetmc_market_daily")
    ap.add_argument("--reference-root",default="data/reference/tsetmc_price_adjustments")
    ap.add_argument("--info-root",default="data/reference/tsetmc_instrument_info")
    ap.add_argument("--timeout",type=float,default=25)
    ap.add_argument("--output",default="reports/tsetmc_corporate_action_check.json")
    args=ap.parse_args()
    root=Path(args.root); refroot=Path(args.reference_root); refroot.mkdir(parents=True,exist_ok=True)
    info_root=Path(args.info_root); info_root.mkdir(parents=True,exist_ok=True)
    market_samples=select_market_samples(root)
    # Use current archive-derived common-equity samples only; stale hard-coded
    # insCodes can be delisted/reclassified and must never abort the validation.
    sample_codes={code:[] for code in market_samples.values()}
    if not sample_codes:
        raise RuntimeError("no current common-equity samples found in daily archive")
    results=[]
    share_change_results=[]
    share_events_source_total=0
    instrument_info_checks=[]
    for ins_code,event_dates in sample_codes.items():
        info_cache=info_root/f"{ins_code}.json.gz"
        if info_cache.exists():
            info_raw=gzip.decompress(info_cache.read_bytes())
        else:
            info_url=f"{archive.BASE}/Instrument/GetInstrumentInfo/{ins_code}"
            info_raw,info_status,info_ctype,info_attempts=archive.request_bytes(
                info_url,timeout=args.timeout,retries=2,max_bytes=2*1024*1024,hard_deadline_seconds=args.timeout)
            if info_status!=200: raise RuntimeError(f"instrument info HTTP {info_status} for {ins_code}")
            archive.write_immutable(info_cache,gzip.compress(info_raw,compresslevel=6,mtime=0))
        info_payload=json.loads(info_raw.decode("utf-8-sig"))
        info_obj=info_payload.get("instrument") or info_payload.get("instrumentInfo") or info_payload
        if isinstance(info_obj,list): info_obj=info_obj[0] if info_obj else {}
        yval=int(info_obj.get("yVal") or -1)
        instrument_id=str(info_obj.get("instrumentID") or "")
        flow=int(info_obj.get("flow") or -1)
        expected_flow={"IRO1":1,"IRO3":2,"IRO5":2,"IRO7":4}.get(instrument_id[:4])
        expected_yval={"IRO3":303,"IRO5":313,"IRO7":309}.get(instrument_id[:4])
        instrument_info_checks.append({"insCode":ins_code,"instrumentID":instrument_id,
            "prefix":instrument_id[:4],"flow":flow,"expected_flow":expected_flow,
            "yVal":yval,"expected_yVal":expected_yval,
            "is_common_equity":expected_yval is not None and yval==expected_yval})
        if expected_yval is None or yval!=expected_yval or expected_flow is None or flow!=expected_flow:
            raise RuntimeError(f"sample instrument {ins_code} failed verified prefix/yVal/flow mapping")
        cache=refroot/f"{ins_code}.json.gz"
        if cache.exists():
            raw=gzip.decompress(cache.read_bytes())
            source="existing_immutable_cache"
        else:
            url=f"{archive.BASE}/ClosingPrice/GetPriceAdjustList/{ins_code}"
            raw,status,ctype,attempts=archive.request_bytes(url,timeout=args.timeout,retries=2,max_bytes=2*1024*1024,hard_deadline_seconds=args.timeout)
            if status!=200: raise RuntimeError(f"priceAdjust HTTP {status} for {ins_code}")
            archive.write_immutable(cache,gzip.compress(raw,compresslevel=6,mtime=0))
            source="downloaded_once"
        payload=json.loads(raw.decode("utf-8-sig"))
        adjustments=payload.get("priceAdjust")
        if not isinstance(adjustments,list): raise RuntimeError(f"priceAdjust missing for {ins_code}")
        by_date={str(x.get("dEven")):x for x in adjustments}
        if not event_dates:
            available=sorted(k for k in by_date if len(k)==8 and k.isdigit())
            if available:
                event_dates=sorted({available[0],available[len(available)//2],available[-1]})
        share_cache=refroot/f"{ins_code}_share_changes.json.gz"
        if share_cache.exists():
            share_raw=gzip.decompress(share_cache.read_bytes())
        else:
            share_url=f"{archive.BASE}/Instrument/GetInstrumentShareChange/{ins_code}"
            share_raw,share_status,share_ctype,share_attempts=archive.request_bytes(
                share_url,timeout=args.timeout,retries=2,max_bytes=5*1024*1024,hard_deadline_seconds=args.timeout)
            if share_status!=200: raise RuntimeError(f"shareChange HTTP {share_status} for {ins_code}")
            archive.write_immutable(share_cache,gzip.compress(share_raw,compresslevel=6,mtime=0))
        share_payload=json.loads(share_raw.decode("utf-8-sig"))
        share_events=share_payload.get("instrumentShareChange")
        if not isinstance(share_events,list): raise RuntimeError(f"instrumentShareChange missing for {ins_code}")
        unique_share={}
        for ev in share_events:
            key=(str(ev.get("dEven")),str(ev.get("numberOfShareOld")),str(ev.get("numberOfShareNew")))
            unique_share[key]=ev
        by_share_date={}
        for (dkey,old_s,new_s),ev in unique_share.items():
            try:
                old_n=float(old_s);new_n=float(new_s)
            except Exception:
                continue
            if len(dkey)!=8 or not dkey.isdigit() or old_n<1000 or new_n<1000: continue
            by_share_date.setdefault(dkey,[]).append((old_n,new_n))
        share_events_source_total += len(by_share_date)
        share_event_dates=sorted(by_share_date)
        if len(share_event_dates)>3:
            chosen_indices=sorted({round(i*(len(share_event_dates)-1)/2) for i in range(3)})
            sampled_share_event_dates=[share_event_dates[i] for i in chosen_indices]
        else:
            sampled_share_event_dates=share_event_dates
        for dkey in sampled_share_event_dates:
            changes=by_share_date[dkey]
            pair=find_event_pair(root,ins_code,dkey)
            event_dt=date.fromisoformat(f"{dkey[:4]}-{dkey[4:6]}-{dkey[6:]}")
            nearby=[]
            for adate,adjrow in by_date.items():
                if len(adate)!=8 or not adate.isdigit() or float(adjrow.get("pClosingNotAdjusted") or 0)<=0:
                    continue
                adt=date.fromisoformat(f"{adate[:4]}-{adate[4:6]}-{adate[6:]}")
                distance=abs((adt-event_dt).days)
                if distance<=7:
                    nearby.append((distance,adate,adjrow))
            if nearby:
                _,matched_date,matched_adj=min(nearby,key=lambda x:x[0])
                expected_share=float(matched_adj["pClosing"])/float(matched_adj["pClosingNotAdjusted"])
                expected_source="priceAdjustList_nearby"
            else:
                matched_date=None
                expected_share=math.prod(old_n/new_n for old_n,new_n in changes)
                expected_source="product_of_share_change_old_over_new"
            observed_share=pair.get("observed_ratio") if pair else None
            share_change_results.append({
              "insCode":ins_code,"event_date":dkey,"share_change_records":len(changes),
              "expected_ratio":expected_share,"expected_source":expected_source,
              "matched_price_adjust_date":matched_date,
              "observed_priceYesterday_ratio":observed_share,
              "matched_within_1pct":(observed_share is not None and abs(observed_share-expected_share)/expected_share<=0.01),
              "bar_pair":pair
            })
        for event in event_dates:
            adj=by_date.get(event)
            event_key,event_row=find_row(root,ins_code,event,lookback=0)
            prev_key,prev_row=find_row(root,ins_code,event,lookback=10)
            # If event row is present, locate the prior observed bar separately.
            prior=None
            if event_row:
                d=date.fromisoformat(f"{event[:4]}-{event[4:6]}-{event[6:]}")
                for offset in range(1,11):
                    day=d-timedelta(days=offset); k=day.strftime("%Y%m%d")
                    p=root/str(day.year)/f"{k}.json.gz"
                    if not p.is_file(): continue
                    rows=archive.parse_list_response(gzip.decompress(p.read_bytes()),archive.DAILY_MEMBER)
                    prior=next((x for x in rows if str(x.get("insCode"))==ins_code),None)
                    if prior: prev_key=k; break
            expected=None; observed=None
            if adj and float(adj.get("pClosingNotAdjusted") or 0)>0:
                expected=float(adj["pClosing"])/float(adj["pClosingNotAdjusted"])
            if event_row and prior and float(prior.get("pClosing") or 0)>0:
                observed=float(event_row.get("priceYesterday") or 0)/float(prior["pClosing"])
            results.append({
              "insCode":ins_code,"event_date":event,"adjustment_record_found":bool(adj),
              "adjustment_record":adj,"event_bar_found":bool(event_row),"event_bar_date":event_key,
              "previous_bar_date":prev_key if prior else None,
              "previous_pClosing":prior.get("pClosing") if prior else None,
              "event_priceYesterday":event_row.get("priceYesterday") if event_row else None,
              "adjustment_ratio_from_priceAdjust":expected,
              "observed_priceYesterday_ratio":observed,
              "ratios_match":(expected is not None and observed is not None and abs(expected-observed)/expected<=1e-4)
            })
    share_matched=sum(x["matched_within_1pct"] for x in share_change_results)
    share_unverifiable=sum(x["observed_priceYesterday_ratio"] is None for x in share_change_results)
    share_mismatched=len(share_change_results)-share_matched-share_unverifiable
    share_verifiable=share_matched+share_mismatched
    report={"test":"CORPORATE_ACTION_ADJUSTMENT_FACTOR_VALIDATION",
            "dynamic_market_samples":market_samples,"sample_instrument_count":len(sample_codes),
            "instrument_info_checks":instrument_info_checks,"results":results,
            "all_ratios_match":bool(results) and all(x["ratios_match"] for x in results),
            "share_change_validation":{"unique_events_in_source":share_events_source_total,
              "unique_events_sampled":len(share_change_results),
              "matched_within_1pct":share_matched,
              "unmatched":share_mismatched,"unverifiable":share_unverifiable,
              "match_rate":share_matched/share_verifiable if share_verifiable else None,
              "results":share_change_results},
            "interpretation":"priceYesterday ratios are checked against PriceAdjustList and independent share-change events. PriceAdjustList alone is not treated as a complete corporate-action inventory."}
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(out.suffix+".tmp")
    if tmp.exists(): raise RuntimeError(f"refusing stale temp {tmp}")
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(out)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report["all_ratios_match"] else 2

if __name__=="__main__": raise SystemExit(main())
