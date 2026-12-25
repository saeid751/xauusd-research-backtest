#!/usr/bin/env python3
"""Deterministic XAUUSD M1/M5/M15 research sweep. Not a trading bot."""
import argparse, hashlib, json, os
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd

FP='6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c'
TFS=(1,5,15)
# IDs sharing a rule are aliases and are evaluated once, never double-counted.
IDS={
'F01_ENGULFING':'engulf','F02_PINBAR':'pin','F03_INSIDE_BAR':'inside','F04_OUTSIDE_BAR':'outside','F05_RANGE_EXPANSION':'range',
'F06_BREAKOUT':'donchian','F07_FAILED_BREAKOUT':'failed','F08_COMPRESSION':'compression','F09_SWING_FAILURE':'sweep','F10_REVERSAL':'rsi',
'F11_TREND_CONTINUATION':'trend','F12_SUPPORT_RESISTANCE':'sr','F13_MARKET_STRUCTURE':'bos','F14_MOMENTUM':'momentum','F15_MEAN_REVERSION':'zscore',
'F16_ICT':'ict','F17_SMC':'ict','F18_FVG':'fvg','F19_IFVG':'fvg','F20_ORDER_BLOCK':'ob','F21_BREAKER':'ob','F22_MITIGATION':'ob',
'F23_LIQUIDITY_SWEEP':'sweep','F24_EQUAL_HIGH_LOW':'equal','F25_PREMIUM_DISCOUNT':'premium','F26_OTE':'fib','F27_TURTLE_SOUP':'sweep',
'F28_SESSION_LEVELS':'opening','F29_DISPLACEMENT':'displacement','F30_LIQUIDITY_RAID':'sweep','F31_SWEEP_MSS_FVG':'ict','F32_ASIAN_RANGE':'opening',
'F33_KILLZONE':'trend','F34_SESSION_INTERACTION':'opening','F35_VWAP_PROXY':'vwap','F36_RSI':'rsi','F37_MACD':'macd','F38_MA':'ema',
'F39_BOLLINGER':'boll','F40_ATR_ADX':'atrtrend','F41_STOCHASTIC':'stoch','F42_CCI_ROC':'cci','F43_QUOTE_VOLUME':'qvol',
'F44_FIBONACCI':'fib','F50_REGIME':'atrtrend','F48_SEQUENTIAL_RULES':'sequence','NDS_123_FLAG':'nds',
'RSI_DIVERGENCE_PROXY':'rsi_divergence','MACD_DIVERGENCE_PROXY':'macd_divergence',
'ORB':'opening','DONCHIAN_20':'donchian','KELTNER':'keltner','WYCKOFF_SPRING_UTAD_PROXY':'sweep','RTM_QM_PROXY':'ob'}
BLOCKED={
'ORDER_FLOW_REAL':'Needs historical trades/aggressor side/footprint/DOM; OHLC Bid/Ask is insufficient.',
'VOLUME_PROFILE_REAL':'Needs consolidated traded volume; Dukascopy volume is quote-side volume.',
'TPO_FULL':'Only a time-at-price quote proxy is possible, not full exchange auction data.',
'NEWS_FUNDAMENTAL':'Needs point-in-time event, consensus, surprise and macro series.',
'FULL_NDS_NODE_SEQUENCE':'Node-to-node/Tensor claims lack a complete executable specification.',
'F45_ELLIOTT_FULL':'A causal, reproducible Elliott wave count and alternate-count policy are not implemented.',
'F46_SHAPE_MOTIF':'Matrix Profile/Shapelet motif discovery is not a standalone entry/exit rule in this runner.',
'F47_BEHAVIOR_MOTIF':'Behavioral motif discovery needs a defined event-to-trade contract.',
'F49_STATISTICAL_ML':'A trained ML pipeline requires nested chronological fitting and leakage controls; not a standalone signal here.',
'HURST_PROXY':'A proper Hurst/variance-ratio estimator is not implemented as a standalone trading rule.',
'USER_WAVE2_4_TO_W3_W5_MTF':'The user-combined Elliott wave 2/4 to 3/5 hypothesis needs causal wave labels, separate W3/W5 hypotheses and closed higher-timeframe context; not fully implemented.',
'HARMONIC_PATTERNS':'Requires a causal swing-anchor algorithm and pre-registered ratio tolerances.',
'GANN_CYCLES':'Requires a fixed origin, scale, angle and calendar/cycle contract; not implemented.',
'FULL_AL_BROOKS':'H1/H2/L1/L2 and discretionary bar-by-bar context are not fully formalized.',
'MATRIX_PROFILE_STAMP_STOMP':'Discovery algorithm, not a trading strategy; not implemented in this OHLC sweep.',
'SHAPELETS_SAX_SFA_DTW_KSHAPE':'Discovery/representation algorithms, not standalone trade rules; not implemented in this OHLC sweep.',
'HMM_BOCPD_PELT_TRACER':'Regime/change-point/causal-pattern tools require a separate fitted pipeline; not standalone trade rules.',
'HAWKES_MICROSTRUCTURE':'Needs event-level trade/quote flow; current OHLC data is insufficient.',
'FULL_ELLIOTT_RTM_WYCKOFF_ALBROOKS':'Discretionary full methods lack a reproducible causal contract; only named proxies are included.'}

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for z in iter(lambda:f.read(1<<20),b''): h.update(z)
 return h.hexdigest()

def read_sha_manifest(root):
 # V2 package uses SHA256SUMS.txt; accept legacy SHA256SUMS too.
 sums_path=next((p for p in (root/'SHA256SUMS.txt',root/'SHA256SUMS') if p.is_file()),None)
 if sums_path is None:
  raise FileNotFoundError('Missing SHA256SUMS.txt (or legacy SHA256SUMS)')
 sums={}
 for ln in sums_path.read_text().splitlines():
  if ln.strip():
   h,p=ln.split(maxsplit=1); sums[p.lstrip('* ./')]=h
 return sums

def load(root):
 m=json.loads((root/'manifest.json').read_text()); assert m['dataset_fingerprint_sha256']==FP and m['dataset']=='XAUUSD_RESEARCH_CLEAN_V2' and m['version']=='v2'
 assert len(m['months'])==142 and m['total_rows']['bid']==m['total_rows']['ask']==5192118
 sums=read_sha_manifest(root)
 assert sha(root/'manifest.json')==sums['manifest.json'], 'manifest.json SHA256 mismatch'
 if 'README.md' in sums and (root/'README.md').is_file(): assert sha(root/'README.md')==sums['README.md'], 'README.md SHA256 mismatch'
 out=[]
 for mo in m['months']:
  assert mo['status']=='PASS'
  ss=[]
  for side in ('bid','ask'):
   r=mo[side]; p=root/r['path']; got=sha(p); assert got==r['sha256']==sums[r['path']]
   d=pd.read_parquet(p); assert len(d)==r['rows'] and list(d.columns)==m['columns']
   t=pd.to_datetime(d.timestamp_utc,utc=True); assert t.is_monotonic_increasing and not t.duplicated().any(); ss.append((t,d))
  (bt,b),(at,a)=ss; assert bt.reset_index(drop=True).equals(at.reset_index(drop=True))
  x=pd.DataFrame({'timestamp':bt})
  for c in ('open','high','low','close'):
   x['b'+c]=b[c].to_numpy('float32'); x['a'+c]=a[c].to_numpy('float32')
  assert (x[['aopen','ahigh','alow','aclose']].to_numpy()>=x[['bopen','bhigh','blow','bclose']].to_numpy()).all()
  for c in ('open','high','low','close'): x['m'+c]=(x['b'+c]+x['a'+c])/2
  x['vol']=(b.volume.to_numpy('float32')+a.volume.to_numpy('float32'))/2; out.append(x)
 d=pd.concat(out,ignore_index=True).sort_values('timestamp').reset_index(drop=True); assert not d.timestamp.duplicated().any() and len(d)==5192118
 d['ns']=d.timestamp.astype('int64'); d['seg']=(d.ns.diff().fillna(0)>72*3600*10**9).cumsum().astype('int32')
 return d

def bars1(d,tf):
 if tf==1:
  b=d[['timestamp','ns','seg','mopen','mhigh','mlow','mclose','bopen','bhigh','blow','bclose','aopen','ahigh','alow','aclose','vol']].copy()
  b.columns=['timestamp','ns','seg','open','high','low','close','bopen','bhigh','blow','bclose','aopen','ahigh','alow','aclose','vol']; b['end']=b.ns+60*10**9
 else:
  x=d[['timestamp','ns','seg','mopen','mhigh','mlow','mclose','vol']].copy(); x['bucket']=(x.ns//(tf*60*10**9))*(tf*60*10**9); rows=[]
  for (seg,k),g in x.groupby(['seg','bucket'],sort=True):
   if len(g)!=tf or np.any(np.diff(g.ns.to_numpy())!=60*10**9): continue
   rows.append((seg,k,k+tf*60*10**9,g.mopen.iloc[0],g.mhigh.max(),g.mlow.min(),g.mclose.iloc[-1],g.vol.sum()))
  b=pd.DataFrame(rows,columns=['seg','bucket','end','open','high','low','close','vol']); b['ns']=b.bucket; b['timestamp']=pd.to_datetime(b.ns,utc=True)
 def add_features(g):
  g=g.copy(); c=g.close; h=g.high; l=g.low
  g['atr']=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1).rolling(14).mean()
  for n in (10,20,50): g['e'+str(n)]=c.ewm(span=n,adjust=False).mean()
  delta=c.diff(); up=delta.clip(lower=0).rolling(14).mean(); dn=(-delta.clip(upper=0)).rolling(14).mean(); g['rsi']=100-100/(1+up/dn.replace(0,np.nan))
  g['z']=(c-c.rolling(50).mean())/c.rolling(50).std(); g['hi20']=h.shift().rolling(20).max(); g['lo20']=l.shift().rolling(20).min()
  g['hi10']=h.shift().rolling(10).max(); g['lo10']=l.shift().rolling(10).min(); g['body']=c-g.open
  g['uw']=h-np.maximum(c,g.open); g['lw']=np.minimum(c,g.open)-l
  g['bbm']=c.rolling(20).mean(); sd=c.rolling(20).std(); g['bbu']=g.bbm+2*sd; g['bbd']=g.bbm-2*sd
  g['macd']=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); g['macds']=g.macd.ewm(span=9,adjust=False).mean()
  g['roc']=c.pct_change(10); g['stoch']=100*(c-l.rolling(14).min())/(h.rolling(14).max()-l.rolling(14).min()).replace(0,np.nan)
  tp=(h+l+c)/3; g['cci']=(tp-tp.rolling(20).mean())/(.015*(tp-tp.rolling(20).mean()).abs().rolling(20).mean())
  g['width']=(g.bbu-g.bbd)/g.bbm; g['widthq']=g.width.shift().rolling(100,min_periods=50).quantile(.2)
  g['prevhi']=h.shift(); g['prevlo']=l.shift(); g['prevop']=g.open.shift(); g['prevcl']=c.shift()
  return g
 # Reset every rolling and EWM feature at large timestamp gaps; no history is carried across missing segments.
 b=pd.concat([add_features(g) for _,g in b.groupby('seg',sort=False)],ignore_index=True)
 return b

def signal(rule,b):
 c,h,l,o,a=b.close,b.high,b.low,b.open,b.atr; s=np.zeros(len(b),dtype='int8')
 bull=c>o; bear=c<o
 def setv(mask,v): s[np.asarray(mask.fillna(False) if hasattr(mask,'fillna') else mask,dtype=bool)]=v
 if rule in ('donchian','bos'): setv(c>b.hi20,1); setv(c<b.lo20,-1)
 elif rule=='ema': setv((b.e10>b.e20)&(b.e10.shift()<=b.e20.shift()),1); setv((b.e10<b.e20)&(b.e10.shift()>=b.e20.shift()),-1)
 elif rule in ('trend','regime'): setv((c>b.e20)&(b.e20>b.e50)&(b.roc>0),1); setv((c<b.e20)&(b.e20<b.e50)&(b.roc<0),-1)
 elif rule=='momentum': setv((b.roc>.002)&(c>b.e20),1); setv((b.roc<-.002)&(c<b.e20),-1)
 elif rule=='rsi': setv((b.rsi.shift()<30)&(b.rsi>=30),1); setv((b.rsi.shift()>70)&(b.rsi<=70),-1)
 elif rule=='zscore': setv((b.z.shift()<-2)&(b.z>=-2),1); setv((b.z.shift()>2)&(b.z<=2),-1)
 elif rule=='boll': setv((c.shift()<b.bbd.shift())&(c>b.bbd),1); setv((c.shift()>b.bbu.shift())&(c<b.bbu),-1)
 elif rule=='engulf': setv(bull&(b.prevcl<b.prevop)&(o<=b.prevcl)&(c>=b.prevop),1); setv(bear&(b.prevcl>b.prevop)&(o>=b.prevcl)&(c<=b.prevop),-1)
 elif rule=='pin': setv((b.lw>2*b.body.abs())&bull&(c>=l+.7*(h-l)),1); setv((b.uw>2*b.body.abs())&bear&(c<=l+.3*(h-l)),-1)
 elif rule=='inside': setv((b.prevhi<h.shift(2))&(b.prevlo>l.shift(2))&(c>b.prevhi),1); setv((b.prevhi<h.shift(2))&(b.prevlo>l.shift(2))&(c<b.prevlo),-1)
 elif rule=='outside': setv((h>b.prevhi)&(l<b.prevlo)&bull,1); setv((h>b.prevhi)&(l<b.prevlo)&bear,-1)
 elif rule in ('sweep','wyckoff'): setv((l<b.lo20)&(c>b.lo20),1); setv((h>b.hi20)&(c<b.hi20),-1)
 elif rule=='failed': setv((b.prevcl>b.hi20.shift())&(c<b.hi20),-1); setv((b.prevcl<b.lo20.shift())&(c>b.lo20),1)
 elif rule in ('ict','smc'): setv((l<b.lo10)&(c>b.lo10)&(c>b.prevhi)&(l>h.shift(2)),1); setv((h>b.hi10)&(c<b.hi10)&(c<b.prevlo)&(h<l.shift(2)),-1)
 elif rule in ('fvg','ifvg'): setv((l>h.shift(2))&bull,1); setv((h<l.shift(2))&bear,-1)
 elif rule in ('ob','breaker','mitigation'): setv((b.prevcl<b.prevop)&(c>b.hi10)&(b.body>1.2*a),1); setv((b.prevcl>b.prevop)&(c<b.lo10)&(-b.body>1.2*a),-1)
 elif rule in ('fib','premium'): mid=(b.hi20+b.lo20)/2; setv((c<mid)&bull,1); setv((c>mid)&bear,-1)
 elif rule=='displacement': setv((b.body>1.5*a)&(c>b.e20),1); setv((-b.body>1.5*a)&(c<b.e20),-1)
 elif rule=='macd': setv((b.macd>b.macds)&(b.macd.shift()<=b.macds.shift()),1); setv((b.macd<b.macds)&(b.macd.shift()>=b.macds.shift()),-1)
 elif rule=='stoch': setv((b.stoch.shift()<20)&(b.stoch>=20),1); setv((b.stoch.shift()>80)&(b.stoch<=80),-1)
 elif rule=='cci': setv((b.cci.shift()<-100)&(b.cci>=-100)&(b.roc>0),1); setv((b.cci.shift()>100)&(b.cci<=100)&(b.roc<0),-1)
 elif rule=='vwap':
  day=b.timestamp.dt.floor('D'); vw=((b.high+b.low+b.close)/3*b.vol).groupby(day).cumsum()/b.vol.groupby(day).cumsum().replace(0,np.nan); setv((c>vw)&(c.shift()<=vw.shift()),1); setv((c<vw)&(c.shift()>=vw.shift()),-1)
 elif rule=='qvol': setv((b.vol>b.vol.shift().rolling(20).mean()*1.8)&(c>b.hi20),1); setv((b.vol>b.vol.shift().rolling(20).mean()*1.8)&(c<b.lo20),-1)
 elif rule=='opening':
  day=b.timestamp.dt.floor('D'); minute=(b.timestamp-day).dt.total_seconds()/60; first=minute<30; q=pd.DataFrame({'d':day,'h':h.where(first),'l':l.where(first)}).groupby('d').agg({'h':'max','l':'min'}); setv((minute>=30)&(c>day.map(q.h)),1); setv((minute>=30)&(c<day.map(q.l)),-1)
 elif rule=='nds': setv((c-c.shift(8)>2*a)&((c-c.shift(3)).abs()<.65*(c-c.shift(8)).abs())&(c>b.prevhi),1); setv((c-c.shift(8)<-2*a)&((c-c.shift(3)).abs()<.65*(c-c.shift(8)).abs())&(c<b.prevlo),-1)
 elif rule=='keltner': setv(c>b.e20+1.5*a,1); setv(c<b.e20-1.5*a,-1)
 elif rule=='range': setv((h-l>1.8*(h-l).rolling(20).mean())&bull,1); setv((h-l>1.8*(h-l).rolling(20).mean())&bear,-1)
 elif rule=='sr':
  setv((l<=b.lo20+.15*a)&(c>b.lo20)&bull,1); setv((h>=b.hi20-.15*a)&(c<b.hi20)&bear,-1)
 elif rule=='equal':
  eqh=(h>=b.hi20-.1*a)&(b.prevhi>=b.hi20.shift()-.1*a.shift()); eql=(l<=b.lo20+.1*a)&(b.prevlo<=b.lo20.shift()+.1*a.shift())
  setv(eql&(c>b.lo20),1); setv(eqh&(c<b.hi20),-1)
 elif rule=='atrtrend':
  am=b.atr.shift().rolling(50).median(); setv((c>b.e20)&(b.e20>b.e50)&(b.atr>am),1); setv((c<b.e20)&(b.e20<b.e50)&(b.atr>am),-1)
 elif rule=='sequence':
  setv((b.prevcl>b.prevop)&bull&(c>b.prevhi),1); setv((b.prevcl<b.prevop)&bear&(c<b.prevlo),-1)
 elif rule=='rsi_divergence':
  setv((l<b.lo10)&(b.rsi>b.rsi.shift().rolling(10).min())&(b.rsi<45),1); setv((h>b.hi10)&(b.rsi<b.rsi.shift().rolling(10).max())&(b.rsi>55),-1)
 elif rule=='macd_divergence':
  setv((l<b.lo10)&(b.macd>b.macd.shift().rolling(10).min()),1); setv((h>b.hi10)&(b.macd<b.macd.shift().rolling(10).max()),-1)
 elif rule=='compression': setv((b.width.shift()<b.widthq)&(c>b.hi20),1); setv((b.width.shift()<b.widthq)&(c<b.lo20),-1)
 else: raise KeyError(rule)
 return s

def stress_returns(pnl, entry_spread, exit_spread, risk):
 # Mid-price fills are the zero-spread base. Stress costs model half-spread paid on entry and exit.
 round_trip_half_spread=0.5*(max(0.0,entry_spread)+max(0.0,exit_spread))
 return pnl/risk, (pnl-1.5*round_trip_half_spread)/risk, (pnl-2.0*round_trip_half_spread)/risk

def run(root,out):
 d=load(root); m1ns=d.ns.to_numpy(); m1seg=d.seg.to_numpy(); ny=d.timestamp.dt.tz_convert('America/New_York'); nd=ny.dt.strftime('%Y-%m-%d').to_numpy(); nm=(ny.dt.hour*60+ny.dt.minute).to_numpy()
 groups=defaultdict(list)
 for i,r in IDS.items(): groups[r].append(i)
 alltr={}; report=[]
 for tf in TFS:
  b=bars1(d,tf)
  for rule,ids in groups.items():
   sig=signal(rule,b); bi=np.flatnonzero(sig); ei=np.searchsorted(m1ns,b.end.to_numpy()[bi]); ok=ei<len(d); ei0=np.minimum(ei,len(d)-1); ok &= m1seg[ei0]==b.seg.to_numpy()[bi]; ok &= ((nm[ei0]>=120)&(nm[ei0]<300))|((nm[ei0]>=420)&(nm[ei0]<600)); bi=bi[ok]; ei=ei[ok]
   tr=[]; last=-1; perday=defaultdict(int); dayr=defaultdict(float)
   for j,k in zip(bi,ei):
    k=int(k); side=int(sig[j]); day=nd[k]
    if k<=last or perday[day]>=2 or dayr[day]<=-2: continue
    atr=float(b.atr.iloc[j])
    if not np.isfinite(atr) or atr<=0: continue
    entry=float(d.mopen.iloc[k]); risk=1.5*atr; sl=entry-side*risk; tp=entry+side*2*risk
    end=k
    while end+1<len(d) and nd[end+1]==day and nm[end+1]<960: end+=1
    exitp=float(d.mopen.iloc[end]); reason='time'; xi=end
    for z in range(k,end+1):
     op=float(d.mopen.iloc[z]); hi=float(d.mhigh.iloc[z]); lo=float(d.mlow.iloc[z])
     if (side>0 and op<=sl) or (side<0 and op>=sl): xi=z; exitp=op; reason='stop_gap'; break
     if (side>0 and op>=tp) or (side<0 and op<=tp): xi=z; exitp=tp; reason='target_gap'; break
     hs=(lo<=sl if side>0 else hi>=sl); ht=(hi>=tp if side>0 else lo<=tp)
     if hs: xi=z; exitp=sl; reason='stop_first' if ht else 'stop'; break
     if ht: xi=z; exitp=tp; reason='target'; break
    pnl=(exitp-entry)*side; entry_spr=float(d.aopen.iloc[k]-d.bopen.iloc[k]); exit_spr=float(d.aopen.iloc[xi]-d.bopen.iloc[xi]); r0,r15,r2=stress_returns(pnl,entry_spr,exit_spr,risk)
    tr.append({'method_ids':'|'.join(ids),'rule':rule,'tf':f'M{tf}','side':side,'entry_time':str(d.timestamp.iloc[k]),'exit_time':str(d.timestamp.iloc[xi]),'day_ny':day,'pnl_r':r0,'pnl_r_1_5x':r15,'pnl_r_2x':r2,'exit':reason,'entry_i':k,'exit_i':xi}); perday[day]+=1; dayr[day]+=r0; last=xi
   key=f'{rule}@M{tf}'; alltr[key]=tr
   for period,lo,hi in [('dev','2016-01-01','2023-01-01'),('val','2023-01-01','2025-01-01'),('lock','2025-01-01','2027-01-01')]:
    sub=[x for x in tr if lo<=x['day_ny']<hi]
    for cost in ('pnl_r','pnl_r_1_5x','pnl_r_2x'):
     v=np.array([x[cost] for x in sub]); wins=v[v>0].sum(); loss=-v[v<0].sum(); eq=v.cumsum(); peak=np.maximum.accumulate(np.r_[0,eq]); dd=(peak[1:]-eq).max(initial=0)
     report.append({'method_ids':'|'.join(ids),'rule':rule,'tf':f'M{tf}','period':period,'cost':cost,'trades':len(v),'win_rate':float((v>0).mean()) if len(v) else None,'expectancy_r':float(v.mean()) if len(v) else None,'pf':float(wins/loss) if loss else None,'net_r':float(v.sum()),'max_dd_r':float(dd)})
 winners=[]
 for key,tr in alltr.items():
  dev=[x['pnl_r_1_5x'] for x in tr if '2016-01-01'<=x['day_ny']<'2023-01-01']; val=[x['pnl_r_1_5x'] for x in tr if '2023-01-01'<=x['day_ny']<'2025-01-01']
  pf=(sum(x for x in val if x>0)/-sum(x for x in val if x<0)) if any(x<0 for x in val) else 0
  if len(dev)>=50 and len(val)>=300 and np.mean(dev)>0 and np.mean(val)>.05 and pf>1.1: winners.append(key)
 combo=[]; combo_by_tf={}
 for tf in TFS:
  tf_winners=[k for k in winners if k.endswith(f'@M{tf}')]
  cand=sorted([x for k in tf_winners for x in alltr[k]],key=lambda x:(x['entry_i'],x['rule']))
  selected=[]; last=-1; cnt=defaultdict(int); dr=defaultdict(float)
  for x in cand:
   if x['entry_i']<=last or cnt[x['day_ny']]>=2 or dr[x['day_ny']]<=-2: continue
   selected.append(x); last=x['exit_i']; cnt[x['day_ny']]+=1; dr[x['day_ny']]+=x['pnl_r']
  combo_by_tf[f'M{tf}']=selected
  combo.extend(selected)
 out.mkdir(parents=True,exist_ok=True); pd.DataFrame(report).to_csv(out/'metrics.csv',index=False)
 trade_cols=['method_ids','rule','tf','side','entry_time','exit_time','day_ny','pnl_r','pnl_r_1_5x','pnl_r_2x','exit','entry_i','exit_i']
 pd.DataFrame([x for a in alltr.values() for x in a],columns=trade_cols).to_csv(out/'trades.csv',index=False)
 pd.DataFrame(combo,columns=trade_cols).to_csv(out/'combined_winners.csv',index=False)
 def cstats(items):
  v=np.array([x['pnl_r_1_5x'] for x in items]); pos=v[v>0].sum(); neg=-v[v<0].sum(); eq=v.cumsum(); peak=np.maximum.accumulate(np.r_[0,eq]); return {'trades':len(v),'win_rate':float((v>0).mean()) if len(v) else None,'expectancy_r':float(v.mean()) if len(v) else None,'profit_factor':float(pos/neg) if neg else None,'net_r':float(v.sum()),'max_drawdown_r':float((peak[1:]-eq).max(initial=0))}
 combo_metrics={tf:{p:cstats([x for x in items if lo<=x['day_ny']<hi]) for p,lo,hi in [('dev','2016-01-01','2023-01-01'),('val','2023-01-01','2025-01-01'),('lock','2025-01-01','2027-01-01')]} for tf,items in combo_by_tf.items()}
 result={'status':'COMPLETED_EXPLORATORY_SWEEP','dataset_fingerprint':FP,'execution_model':'ZERO_SPREAD_MID_PRICE_BASE','base_fill':'mid=(Bid+Ask)/2 for all long/short entries, exits, SL and TP checks','stress_costs':'1.5x and 2.0x observed half-spread round-trip; no spread deducted in base','months':142,'m1_rows_each_side':5192118,'sha256_verified_files':284,'bid_ask_timestamp_pairs_verified':142,'method_ids':len(IDS),'unique_rules':len(groups),'runs':len(groups)*3,'selected_method_timeframes':winners,'combined_trades_by_timeframe':{tf:len(items) for tf,items in combo_by_tf.items()},'combined_metrics_cost_1_5x_by_timeframe':combo_metrics,'blocked':BLOCKED,'caveats':['ICT/SMC/RTM/Wyckoff/Elliott/NDS entries are explicit OHLC proxies, not full discretionary systems.','Order Flow and real Volume Profile are blocked because quote-volume is not consolidated traded volume.','M1/M5/M15 signals execute on next M1 mid-price; zero spread applies to every month and timeframe. Observed Bid/Ask retained only for integrity checks and 1.5x/2.0x spread stress.','SL=1.5 ATR, TP=2R, one position, max 2 trades/day, daily -2R, NY sessions 02-05 and 07-10, flatten 16:00.','Dev 2016-22, Val 2023-24, Lockbox 2025-26; Lockbox never selects candidates.','No news blackout, commission/swap, DSR/PBO/WFE or nested walk-forward; candidates are not certified profitable.']}
 (out/'report.json').write_text(json.dumps(result,indent=2)); return result

if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--data-root',default=os.getenv('XAUUSD_DATA_ROOT')); ap.add_argument('--output',default='reports/xauusd-method-sweep'); a=ap.parse_args()
 if not a.data_root: raise SystemExit('Set --data-root or XAUUSD_DATA_ROOT to the existing V2 local folder. No data download is performed.')
 print(json.dumps(run(Path(a.data_root),Path(a.output)),indent=2))
