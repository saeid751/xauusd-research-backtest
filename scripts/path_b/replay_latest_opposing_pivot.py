#!/usr/bin/env python3
"""Controlled latest-opposing-pivot stop replay on the frozen 767 Plan B chains."""
from __future__ import annotations
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio

FROZEN_SHA='98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb'
ARCHIVE_SHA='adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5'
EVENT_ZIP_SHA='4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603'
SPLITS={'DEV':596,'VAL':171}
PIVOT_TYPES={
 'DOUBLE_BOTTOM':'LHL','INVERSE_HEAD_AND_SHOULDERS':'LHLHL','TRIPLE_BOTTOM':'LHLHL',
 'ASCENDING_TRIANGLE':'HLHL','CUP_AND_HANDLE':'HLHL',
 'DOUBLE_TOP':'HLH','HEAD_AND_SHOULDERS':'HLHLH','TRIPLE_TOP':'HLHLH',
 'DESCENDING_TRIANGLE':'LHLH','SYMMETRICAL_TRIANGLE':None,
}

def sha256(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def sha256_from_zip_member(zip_path,name):
 with zipfile.ZipFile(zip_path) as z: data=z.read(name)
 return hashlib.sha256(data).hexdigest()

def latest_opposing_pivot(pattern,direction,indices,prices):
 typ=PIVOT_TYPES.get(pattern)
 if typ is None or len(indices)!=len(prices) or len(indices)!=len(typ):
  raise ValueError(f'Unsupported/malformed pivot sequence: {pattern}')
 wanted='L' if direction=='LONG' else 'H' if direction=='SHORT' else None
 if wanted is None: raise ValueError(f'Invalid directional event: {direction}')
 matches=[i for i,t in enumerate(typ) if t==wanted]
 if not matches: raise ValueError(f'No opposing protective pivot in {pattern}')
 k=matches[-1]
 return int(indices[k]),float(prices[k]),typ[k]

def load_events(zip_path):
 with zipfile.ZipFile(zip_path) as z:
  with z.open('classic_pattern_events.csv') as f: ev=pd.read_csv(f)
 if len(ev)!=1529491: raise RuntimeError(f'Classic event row count mismatch: {len(ev)}')
 return ev

def load_m1(root):
 paths=sorted(Path(root).glob('M1_20??_??.csv'))
 paths=[p for p in paths if p.stem[4:8].isdigit() and 2016<=int(p.stem[4:8])<=2024]
 if len(paths)!=108: raise RuntimeError(f'Expected 108 M1 source files, got {len(paths)}')
 parts=[]; manifest=[]
 for p in paths:
  x=pd.read_csv(p,usecols=['time','open','high','low','close'])
  d=pd.DataFrame({'timestamp':pd.to_datetime(pd.to_numeric(x.time,errors='coerce'),unit='s',utc=True,errors='coerce')})
  for c in ('open','high','low','close'): d[c]=pd.to_numeric(x[c],errors='coerce')
  d=d.dropna().sort_values('timestamp',kind='stable')
  if not ((d.high>=d[['open','close','low']].max(axis=1))&(d.low<=d[['open','close','high']].min(axis=1))).all(): raise RuntimeError(f'Bad OHLC: {p.name}')
  parts.append(d); manifest.append({'file':p.name,'rows':len(d),'sha256':sha256(p)})
 m=pd.concat(parts,ignore_index=True).sort_values('timestamp',kind='stable').reset_index(drop=True)
 dup=m[m.timestamp.duplicated(keep=False)]; groups=excess=0
 for ts,g in dup.groupby('timestamp',sort=False):
  if len(g[['open','high','low','close']].drop_duplicates())>1: raise RuntimeError(f'Conflicting duplicate {ts}')
  groups+=1; excess+=len(g)-1
 m=m.drop_duplicates('timestamp',keep='first').reset_index(drop=True)
 if len(m)!=3211071: raise RuntimeError(f'M1 row count mismatch: {len(m)}')
 if m.timestamp.min()!=pd.Timestamp('2016-01-01 02:00:00',tz='UTC') or m.timestamp.max()!=pd.Timestamp('2024-12-31 21:59:00',tz='UTC'): raise RuntimeError('Unexpected M1 bounds')
 return m,manifest,{'duplicate_groups':groups,'duplicate_excess_rows':excess}

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--m1-dir',required=True,type=Path); ap.add_argument('--chains-zip',required=True,type=Path)
 ap.add_argument('--events-zip',required=True,type=Path); ap.add_argument('--out',required=True,type=Path)
 a=ap.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.chains_zip) as z:
  with z.open('strict_confluence_767.csv') as f: chains=pd.read_csv(f)
 if len(chains)!=767 or chains.candidate_id.duplicated().any() or sha256_from_zip_member(a.chains_zip,'strict_confluence_767.csv')!=FROZEN_SHA: raise RuntimeError('Frozen 767-chain integrity failure')
 if chains.split.value_counts().to_dict()!=SPLITS: raise RuntimeError('Frozen split mismatch')
 if sha256(a.events_zip)!=EVENT_ZIP_SHA: raise RuntimeError('Classic event artifact ZIP SHA mismatch')
 ev=load_events(a.events_zip)
 m1,manifest,dups=load_m1(a.m1_dir)
 ts_index=pd.Index(m1.timestamp); op=m1.open.to_numpy(float)
 selected=[]; signals=[]
 for row,c in chains.iterrows():
  trigger=pd.Timestamp(c.m1_breakout_time); entry_time=pd.Timestamp(c.entry_time)
  if entry_time!=trigger+pd.Timedelta(minutes=1): raise RuntimeError(f'Frozen entry contract mismatch row={row}')
  if c.split not in SPLITS or entry_time>=pd.Timestamp('2025-01-01',tz='UTC'): raise RuntimeError('Split/lockbox violation')
  mi=int(ts_index.searchsorted(entry_time))
  if mi>=len(m1): raise RuntimeError(f'No M1 entry row={row}')
  delay=(m1.timestamp.iloc[mi]-entry_time).total_seconds()
  if delay<0 or delay>180: raise RuntimeError(f'No eligible next M1 entry row={row}')
  entry=float(op[mi])
  for tf in ('M1','M5','M30'):
   eid=int(c[f'{tf.lower()}_event_id'])
   if eid<0 or eid>=len(ev): raise RuntimeError(f'Event ID out of range {tf} {eid}')
   e=ev.iloc[eid]
   if e.timeframe!=tf or e.split!=c.split or e.direction!=c.direction: raise RuntimeError(f'Event identity mismatch {tf} event={eid} row={row}')
   if str(e.pattern)!=str(c[f'{tf.lower()}_pattern']): raise RuntimeError(f'Pattern identity mismatch {tf} event={eid}')
   if pd.isna(e.confirmation_time) or pd.Timestamp(e.confirmation_time)>trigger: raise RuntimeError(f'Pivot not confirmed by frozen trigger {tf} event={eid}')
   ix=[int(v) for v in str(e.pivot_indices).split(';')]; px=[float(v) for v in str(e.pivot_prices).split(';')]
   pivot_i,anchor,pivot_type=latest_opposing_pivot(e.pattern,e.direction,ix,px)
   atr=float(e.atr)
   if not np.isfinite(atr) or atr<=0: raise RuntimeError(f'Invalid event ATR {tf} event={eid}')
   if not pd.isna(e.breakout_time) and pd.Timestamp(e.breakout_time)>trigger: raise RuntimeError('Future event breakout leakage')
   stop=anchor-(1 if c.direction=='LONG' else -1)*0.25*atr
   risk=(1 if c.direction=='LONG' else -1)*(entry-stop); ratio=risk/atr
   status='ELIGIBLE' if 0.5<=ratio<=2.0 else 'WRONG_SIDE' if ratio<=0 else 'BELOW_MIN_OWN_TF_ATR' if ratio<0.5 else 'ABOVE_MAX_OWN_TF_ATR'
   selected.append({'row_id':row,'candidate_id':c.candidate_id,'split':c.split,'stop_tf':tf,'event_id':eid,'pattern':e.pattern,'direction':c.direction,
    'pivot_type':pivot_type,'pivot_index':pivot_i,'anchor_price':anchor,'atr_event':atr,'entry_time':str(entry_time),'entry_price':entry,
    'stop_price':stop,'risk_price':risk,'risk_atr_own_tf':ratio,'eligibility':status})
   signals.append({'candidate_id':c.candidate_id,'split':c.split,'direction':c.direction,'breakout_time':trigger,
    'timeframe':'M1','pivot_prices':str(anchor),'atr':atr,'stop_tf':tf})
 if len(selected)!=2301: raise RuntimeError(f'Expected 2301 selected pivots, got {len(selected)}')
 elig=pd.DataFrame(selected); sig=pd.DataFrame(signals); elig.to_csv(a.out/'latest_opposing_pivot_eligibility.csv',index=False)
 summaries=[]; trades_all=[]; skips_all=[]
 for tf in ('M1','M5','M30'):
  for split in ('DEV','VAL'):
   sub=sig[(sig.stop_tf==tf)&(sig.split==split)].copy()
   for tp in (1.,2.,3.):
    cfg=PortfolioConfig(buffer_atr=0.25,tp_r=tp,max_hold_m1_bars=240,max_trades_per_ny_day=2,daily_stop_r=-2.,entry_delay_seconds=180,close_hour_ny=16,min_stop_atr=0.5,max_stop_atr=2.)
    tr,sk=simulate_portfolio(sub,m1,cfg)
    for x in tr: x.update({'split':split,'stop_tf':tf,'tp_r':tp})
    for x in sk: x.update({'split':split,'stop_tf':tf,'tp_r':tp})
    trades_all+=tr; skips_all+=sk
    r=np.asarray([x['R'] for x in tr],float); wins=r[r>0].sum(); losses=-r[r<0].sum()
    eq=np.cumsum(r); dd=eq-np.maximum.accumulate(np.r_[0.,eq])[1:] if len(r) else np.array([])
    summaries.append({'split':split,'stop_tf':tf,'tp_r':tp,'input_signals':len(sub),'pre_portfolio_eligible':int(((elig.stop_tf==tf)&(elig.split==split)&(elig.eligibility=='ELIGIBLE')).sum()),
     'trades':len(r),'win_rate':float((r>0).mean()) if len(r) else None,'expectancy_R':float(r.mean()) if len(r) else None,
     'PF':float(wins/losses) if losses else None,'total_R':float(r.sum()) if len(r) else 0.,'max_DD_R':float(dd.min()) if len(dd) else 0.,'skipped':len(sk)})
 pd.DataFrame(trades_all).to_csv(a.out/'portfolio_trades.csv',index=False); pd.DataFrame(skips_all).to_csv(a.out/'portfolio_skips.csv',index=False)
 pd.DataFrame(summaries).to_csv(a.out/'portfolio_summary.csv',index=False)
 audit={'status':'COMPLETED_LATEST_OPPOSING_PIVOT_REPLAY','frozen_chain_sha256':FROZEN_SHA,'frozen_chains':len(chains),'split_counts':SPLITS,
  'classic_event_artifact_zip_sha256':EVENT_ZIP_SHA,'classic_event_rows':len(ev),'selected_pivot_rows':len(selected),'source_m1_files':len(manifest),'m1_rows':len(m1),
  'm1_manifest':manifest,'cross_month_duplicates':dups,'stop_definition':'Latest confirmed opposing swing pivot in each selected classical pattern: last L pivot for LONG; last H pivot for SHORT.',
  'causality':'Each source event confirmation_time must be <= frozen M1 breakout trigger; event breakout cannot be after trigger. Entry remains frozen next M1 open.',
  'buffer':'0.25 x same-timeframe event ATR; ATR is taken from source event breakout bar close. Eligibility remains 0.5-2.0 same-timeframe ATR.',
  'portfolio_rules':'One global position per split and stop variant; max 2 trades per NY day; daily stop -2R; 16:00 NY exit; max hold 240 M1 bars; stop-first, gap-aware BID OHLC.',
  'lockbox_2025_plus_used':False,'bid_only':True,'ask_reconstructed':False,'spread_slippage_commission_swap_modelled':False,'profitability_claim':False,
  'limitations':['BID-only OHLC; no ASK, spread, slippage, commissions, swap or tick path.','VAL is holdout/descriptive and not used for selection.','No nested walk-forward, confidence intervals, DSR, PBO, WFE or multiple-testing correction.','R is not converted to account currency or 0.5% account sizing.']}
 (a.out/'audit.json').write_text(json.dumps(audit,indent=2,default=str),encoding='utf-8')
 (a.out/'README.md').write_text('Controlled latest-opposing-pivot replay on frozen Plan B 767 chains. No risk-cap relaxation. BID-only research proxy; not validated profitability.\n',encoding='utf-8')
 print(json.dumps({'status':audit['status'],'selected':len(selected),'summary':summaries,'duplicates':dups},indent=2))

if __name__=='__main__': main()
