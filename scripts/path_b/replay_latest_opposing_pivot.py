#!/usr/bin/env python3
"""Controlled latest-opposing-pivot stop replay on the frozen 767 Plan B chains."""
from __future__ import annotations
import argparse, hashlib, json, zipfile, re
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio

FROZEN_SHA='98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb'
ARCHIVE_SHA='adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5'
EVENT_CSV_SHA='9a2bcb373257978db101424d48a350081f370f669d30925262e658aa163961b5'
SPLITS={'DEV':596,'VAL':171}
PIVOT_TYPES={
 'DOUBLE_BOTTOM':('LHL',),'INVERSE_HEAD_AND_SHOULDERS':('LHLHL',),'TRIPLE_BOTTOM':('LHLHL',),
 'ASCENDING_TRIANGLE':('HLHL','LHLH'),'CUP_AND_HANDLE':('HLHL',),
 'DOUBLE_TOP':('HLH',),'HEAD_AND_SHOULDERS':('HLHLH',),'TRIPLE_TOP':('HLHLH',),
 'DESCENDING_TRIANGLE':('HLHL','LHLH'),
}

def sha256(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()


def classify_pivot_types(indices,prices,bars,tolerance=1e-5):
 if len(indices)!=len(prices) or not indices: raise ValueError('Malformed pivot index/price arrays')
 if any(i<0 or i>=len(bars) for i in indices): raise ValueError('Pivot index outside timeframe bars')
 if any(b<a for a,b in zip(indices,indices[1:])): raise ValueError('Pivot indices are not chronological')
 out=[]
 hi=bars.high.to_numpy(float); lo=bars.low.to_numpy(float)
 for i,p in zip(indices,prices):
  is_high=abs(float(p)-hi[i])<=tolerance
  is_low=abs(float(p)-lo[i])<=tolerance
  if is_high==is_low:
   raise ValueError(f'Pivot price does not identify exactly one OHLC extreme at index={i}: price={p}, high={hi[i]}, low={lo[i]}')
  out.append('H' if is_high else 'L')
 return ''.join(out)

def validate_pattern_sequence(pattern,sequence):
 allowed=PIVOT_TYPES.get(pattern)
 if allowed is None or sequence not in allowed:
  raise ValueError(f'OHLC-derived pivot sequence {sequence} is inconsistent with pattern {pattern}; allowed={allowed}')
 return sequence

def latest_opposing_pivot(pattern,direction,indices,prices,pivot_types):
 if len(indices)!=len(prices) or len(indices)!=len(pivot_types) or not pivot_types or set(pivot_types)-{'H','L'}:
  raise ValueError(f'Malformed OHLC-derived pivot sequence: {pattern}')
 validate_pattern_sequence(pattern,pivot_types)
 wanted='L' if direction=='LONG' else 'H' if direction=='SHORT' else None
 if wanted is None: raise ValueError(f'Invalid directional event: {direction}')
 matches=[i for i,t in enumerate(pivot_types) if t==wanted]
 if not matches: raise ValueError(f'No opposing protective pivot in {pattern}')
 k=matches[-1]
 return int(indices[k]),float(prices[k]),pivot_types[k]

def build_timeframes_by_split(m1):
 rules={'M5':'5min','M15':'15min','M30':'30min','H1':'1h','H4':'4h','D1':'1D'}
 out={'M1':m1.copy()}
 z=m1.set_index('timestamp')
 for tf,rule in rules.items():
  d=z.resample(rule,label='left',closed='left').agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),n=('close','count'))
  if tf in ('M5','M15','M30','H1','H4'): d=d[d.n=={'M5':5,'M15':15,'M30':30,'H1':60,'H4':240}[tf]]
  else: d=d[d.n>=600]
  out[tf]=d.dropna(subset=['open','high','low','close']).reset_index()[['timestamp','open','high','low','close']]
 expected={'M1':3211071,'M5':640570,'M15':211938,'M30':104711,'H1':51116,'H4':10092,'D1':2322}
 for tf,n in expected.items():
  if len(out[tf])!=n: raise RuntimeError(f'{tf} resample mismatch: expected {n}, got {len(out[tf])}')
 splits={}
 for tf,d in out.items():
  splits[tf]={}
  for split,lo,hi in (
   ('DEV',pd.Timestamp('2016-01-01',tz='UTC'),pd.Timestamp('2022-12-31 23:59:59.999999',tz='UTC')),
   ('VAL',pd.Timestamp('2023-01-01',tz='UTC'),pd.Timestamp('2024-12-31 23:59:59.999999',tz='UTC'))):
   splits[tf][split]=d[(d.timestamp>=lo)&(d.timestamp<=hi)].reset_index(drop=True)
 return splits,{tf:len(d) for tf,d in out.items()}

def load_events(csv_path):
 if sha256(csv_path)!=EVENT_CSV_SHA: raise RuntimeError('Classic event CSV SHA mismatch')
 ev=pd.read_csv(csv_path)
 if len(ev)!=1529491: raise RuntimeError(f'Classic event row count mismatch: {len(ev)}')
 return ev

def load_m1(root):
 paths=sorted(Path(root).rglob('M1_20??_??.csv'))
 paths=[p for p in paths if re.fullmatch(r'M1_(201[6-9]|202[0-4])_(0[1-9]|1[0-2])',p.stem)]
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
 ap.add_argument('--m1-dir',required=True,type=Path); ap.add_argument('--chains-csv',required=True,type=Path)
 ap.add_argument('--events-csv',required=True,type=Path); ap.add_argument('--out',required=True,type=Path)
 a=ap.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
 if sha256(a.chains_csv)!=FROZEN_SHA: raise RuntimeError('Frozen 767-chain CSV SHA mismatch')
 chains=pd.read_csv(a.chains_csv)
 if len(chains)!=767 or chains.candidate_id.duplicated().any(): raise RuntimeError('Frozen 767-chain integrity failure')
 if chains.split.value_counts().to_dict()!=SPLITS: raise RuntimeError('Frozen split mismatch')
 ev=load_events(a.events_csv)
 m1,manifest,dups=load_m1(a.m1_dir)
 bars_by_tf,tf_counts=build_timeframes_by_split(m1)
 ts_index=pd.Index(m1.timestamp); op=m1.open.to_numpy(float)
 sequence_counts={}
 selected=[]; signals=[]
 for row,c in chains.iterrows():
  trigger=pd.Timestamp(c.m1_breakout_time); entry_time=pd.Timestamp(c.entry_time)
  if entry_time!=trigger+pd.Timedelta(minutes=1): raise RuntimeError(f'Frozen entry contract mismatch row={row}')
  if c.split not in SPLITS or entry_time>=pd.Timestamp('2025-01-01',tz='UTC'): raise RuntimeError('Split/lockbox violation')
  mi=int(ts_index.searchsorted(entry_time))
  if mi>=len(m1):
   delay=float('inf'); entry_available=False; entry=float('nan')
  else:
   delay=(m1.timestamp.iloc[mi]-entry_time).total_seconds()
   entry_available=(0<=delay<=180)
   entry=float(op[mi]) if entry_available else float('nan')
  for tf in ('M1','M5','M30'):
   eid=int(c[f'{tf.lower()}_event_id'])
   if eid<0 or eid>=len(ev): raise RuntimeError(f'Event ID out of range {tf} {eid}')
   e=ev.iloc[eid]
   if e.timeframe!=tf or e.split!=c.split or e.direction!=c.direction: raise RuntimeError(f'Event identity mismatch {tf} event={eid} row={row}')
   if str(e.pattern)!=str(c[f'{tf.lower()}_pattern']): raise RuntimeError(f'Pattern identity mismatch {tf} event={eid}')
   if pd.isna(e.confirmation_time) or pd.Timestamp(e.confirmation_time)>trigger: raise RuntimeError(f'Pivot not confirmed by frozen trigger {tf} event={eid}')
   ix=[int(v) for v in str(e.pivot_indices).split(';')]; px=[float(v) for v in str(e.pivot_prices).split(';')]
   tf_bars=bars_by_tf[tf][c.split]
   if not ix or ix[-1]>=len(tf_bars): raise RuntimeError(f'Pivot index out of bounds {tf} event={eid}')
   first_ts=pd.Timestamp(e.first_pivot_time); last_ts=pd.Timestamp(e.last_pivot_time)
   if tf_bars.timestamp.iloc[ix[0]]!=first_ts or tf_bars.timestamp.iloc[ix[-1]]!=last_ts:
    raise RuntimeError(f'Pivot index/time mapping mismatch {tf} event={eid}')
   ci=int(e.confirmation_index); confirm_ts=pd.Timestamp(e.confirmation_time)
   if ci<0 or ci>=len(tf_bars) or tf_bars.timestamp.iloc[ci]!=confirm_ts or ix[-1]>=ci:
    raise RuntimeError(f'Confirmation index/time mismatch {tf} event={eid}')
   if any(tf_bars.timestamp.iloc[i]>confirm_ts for i in ix):
    raise RuntimeError(f'Pivot occurs after confirmation {tf} event={eid}')
   pivot_sequence=classify_pivot_types(ix,px,tf_bars)
   pivot_i,anchor,pivot_type=latest_opposing_pivot(e.pattern,e.direction,ix,px,pivot_sequence)
   sequence_counts[f'{tf}:{e.pattern}:{pivot_sequence}']=sequence_counts.get(f'{tf}:{e.pattern}:{pivot_sequence}',0)+1
   atr=float(e.atr)
   if not np.isfinite(atr) or atr<=0: raise RuntimeError(f'Invalid event ATR {tf} event={eid}')
   if not pd.isna(e.breakout_time) and pd.Timestamp(e.breakout_time)>trigger: raise RuntimeError('Future event breakout leakage')
   stop=anchor-(1 if c.direction=='LONG' else -1)*0.25*atr
   risk=(1 if c.direction=='LONG' else -1)*(entry-stop) if entry_available else float('nan')
   ratio=risk/atr if entry_available else float('nan')
   status='NO_ENTRY_WITHIN_180S' if not entry_available else 'ELIGIBLE' if 0.5<=ratio<=2.0 else 'WRONG_SIDE' if ratio<=0 else 'BELOW_MIN_OWN_TF_ATR' if ratio<0.5 else 'ABOVE_MAX_OWN_TF_ATR'
   selected.append({'row_id':row,'candidate_id':c.candidate_id,'split':c.split,'stop_tf':tf,'event_id':eid,'pattern':e.pattern,'direction':c.direction,
    'pivot_type':pivot_type,'pivot_sequence':pivot_sequence,'pivot_index':pivot_i,'anchor_price':anchor,'atr_event':atr,'entry_time':str(entry_time),'entry_price':entry,
    'stop_price':stop,'risk_price':risk,'entry_delay_seconds':delay,'risk_atr_own_tf':ratio,'eligibility':status})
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
  'classic_event_csv_sha256':EVENT_CSV_SHA,'classic_event_rows':len(ev),'selected_pivot_rows':len(selected),'source_m1_files':len(manifest),'m1_rows':len(m1),
  'm1_manifest':manifest,'cross_month_duplicates':dups,'timeframe_bar_counts':tf_counts,'ohlc_derived_pivot_sequence_counts':sequence_counts,'stop_definition':'Latest confirmed opposing swing pivot selected from actual same-timeframe OHLC: each stored pivot price must match exactly one of that bar high/low; last L for LONG and last H for SHORT. Triangle sequences are not assumed to start with H or L; their actual OHLC sequence is validated against both alternating forms.',
  'causality':'Each source event confirmation_time must be <= frozen M1 breakout trigger; event breakout cannot be after trigger. Entry remains frozen next M1 open.',
  'buffer':'0.25 x same-timeframe event ATR; source detector records ATR at the event confirmation bar. Eligibility remains 0.5-2.0 same-timeframe ATR.',
  'portfolio_rules':'One global position per split and stop variant; max 2 trades per NY day; daily stop -2R; 16:00 NY exit; max hold 240 M1 bars; stop-first, gap-aware BID OHLC.',
  'lockbox_2025_plus_used':False,'bid_only':True,'ask_reconstructed':False,'spread_slippage_commission_swap_modelled':False,'profitability_claim':False,
  'limitations':['BID-only OHLC; no ASK, spread, slippage, commissions, swap or tick path.','VAL is holdout/descriptive and not used for selection.','No nested walk-forward, confidence intervals, DSR, PBO, WFE or multiple-testing correction.','R is not converted to account currency or 0.5% account sizing.']}
 (a.out/'audit.json').write_text(json.dumps(audit,indent=2,default=str),encoding='utf-8')
 (a.out/'README.md').write_text('Controlled latest-opposing-pivot replay on frozen Plan B 767 chains. No risk-cap relaxation. BID-only research proxy; not validated profitability.\n',encoding='utf-8')
 print(json.dumps({'status':audit['status'],'selected':len(selected),'summary':summaries,'duplicates':dups},indent=2))

if __name__=='__main__': main()
