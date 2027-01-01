import os, json, hashlib, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from numba import njit
warnings.filterwarnings('ignore')
SRC=Path('/mnt/data/lite_m1/XAUUSD_L_M1_2016-2024_DEV_VAL.csv.gz')
ONLY_TF=os.environ.get('ONLY_TF','').strip()
TOL_ATR=float(os.environ.get('TOL_ATR','0.25'))
TOL_TAG=str(TOL_ATR).replace('.','p')
SPREAD_FLOOR=int(os.environ.get('SPREAD_FLOOR','0'))
SUFFIX=f'_tol_{TOL_TAG}' if TOL_ATR!=.25 else ''
if SPREAD_FLOOR: SUFFIX+=f'_spreadfloor_{SPREAD_FLOOR}'
OUT=Path('/mnt/data/lite_elliott_fib_confluence_v2') / (f'{ONLY_TF}{SUFFIX}' if ONLY_TF else 'ALL')
OUT.mkdir(parents=True,exist_ok=True)
TF={'M5':('5min',5,.60,15),'M15':('15min',15,.60,45),'M30':('30min',30,.60,90),'H1':('1h',60,.60,180),'H4':('4h',240,.50,720),'D1':('1D',1440,.50,4320),'W1':('W-MON',10080,.35,30240)}
RETR=[.382,.5,.618,.786];EXT=[.618,1.,1.272,1.618,2.];KS=[3,5,10,20];MAXH=200

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()

def load():
 d=pd.read_csv(SRC,compression='gzip')
 d['time']=pd.to_datetime(d['<DATE>']+' '+d['<TIME>'],format='%Y.%m.%d %H:%M:%S',utc=True)
 d=d.rename(columns={'<OPEN>':'open','<HIGH>':'high','<LOW>':'low','<CLOSE>':'close','<SPREAD>':'spread_points'})
 d=d[['time','open','high','low','close','spread_points']].sort_values('time').set_index('time')
 if d.index.has_duplicates:raise ValueError('duplicate timestamps')
 bad=(d.high-d.low)>10.;d=d.loc[~bad].copy()
 d['spread_ok']=(d.spread_points>=0)&(d.spread_points<=455)
 d['spread_entry']=d.spread_points.where(d.spread_ok,np.nan)*.01
 if SPREAD_FLOOR>0:d.loc[d.spread_ok&(d.spread_points==0),'spread_entry']=SPREAD_FLOOR*.01
 d['spread_exit']=d['spread_entry'];d['spread_entry_first']=d['spread_entry'].fillna(-999.)
 return d,int(bad.sum())

def resample(m1,tf):
 rule,mins,minfrac,gap=TF[tf];g=m1.resample(rule,origin='start_day',label='left',closed='left')
 z=pd.DataFrame(index=g.size().index)
 for c,a in [('open','first'),('high','max'),('low','min'),('close','last')]:z[c]=getattr(g[c],a)()
 z['spread_entry']=g.spread_entry_first.first().replace(-999.,np.nan);z['spread_exit']=g.spread_exit.max();z['entry_ok']=z.spread_entry.notna();z['bar_ok']=g.spread_ok.mean()>=.8
 z['n']=g.close.count();return z[z.n>=max(1,int(mins*minfrac))].dropna(subset=['open','high','low','close'])

def segs(ix,gap):
 dif=np.diff(ix.asi8);return np.r_[0,np.where(dif>gap*60*1e9)[0]+1,len(ix)]

def pivots(d,k,gap):
 h=d.high.to_numpy();l=d.low.to_numpy();ix=d.index;n=len(d)
 mh=maximum_filter1d(h,size=2*k+1,mode='nearest');ml=minimum_filter1d(l,size=2*k+1,mode='nearest');valid=np.zeros(n,bool)
 cuts=segs(ix,gap)
 for a,b in zip(cuts[:-1],cuts[1:]):
  if b-a>2*k:valid[a+k:b-k]=True
 ph=valid&(h==mh)&(h>np.r_[h[0],h[:-1]])&(h>=np.r_[h[1:],h[-1]])
 pl=valid&(l==ml)&(l<np.r_[l[0],l[:-1]])&(l<=np.r_[l[1:],l[-1]])
 ids=np.flatnonzero(ph|pl);typ=np.where(ph[ids],1,0);pr=np.where(typ==1,h[ids],l[ids]);out=[]
 for i,t,p in zip(ids,typ,pr):
  ci=i+k
  if out and out[-1]['type']==int(t):
   better=(p>out[-1]['price']) if t==1 else (p<out[-1]['price'])
   if better:out[-1]={'i':int(i),'ci':int(ci),'type':int(t),'price':float(p),'time':ix[i],'confirm_time':ix[ci]}
  else:out.append({'i':int(i),'ci':int(ci),'type':int(t),'price':float(p),'time':ix[i],'confirm_time':ix[ci]})
 return out

def atr_series(d,gap):
 out=np.full(len(d),np.nan);ix=d.index;cuts=segs(ix,gap)
 for a,b in zip(cuts[:-1],cuts[1:]):
  if b-a<15:continue
  z=d.iloc[a:b];prev=z.close.shift(1);tr=pd.concat([z.high-z.low,(z.high-prev).abs(),(z.low-prev).abs()],axis=1).max(axis=1)
  out[a:b]=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean().to_numpy()
 return out

def split(t):
 y=t.year
 return 'DEV_2016_2020' if y<=2020 else ('VAL_2021_2022' if y<=2022 else 'OOS_2023_2024')

def overlap_zones(p0,p1,A,B,atr,direction,retr_levels=RETR,ext_levels=EXT):
 L=abs(p1-p0);tol=max(TOL_ATR*atr,.005*L);out=[]
 for rr in retr_levels:
  rp=p1-direction*L*rr
  for ee in ext_levels:
   ep=B-direction*abs(A-p1)*ee;lo=max(rp-tol,ep-tol);hi=min(rp+tol,ep+tol)
   if lo<=hi:out.append({'retr_level':rr,'ext_level':ee,'retr_price':rp,'ext_price':ep,'zone_low':lo,'zone_high':hi,'zone_mid':(lo+hi)/2,'zone_width':hi-lo,'center_gap_atr':abs(rp-ep)/atr,'tol_atr':tol/atr})
 return out

@njit
def simulate(op,hi,lo,cl,sp_entry,sp_exit,entry_ok,bar_ok,ei,side,stop,tp,maxh):
 n=len(op)
 if ei>=n or not entry_ok[ei] or not np.isfinite(sp_entry[ei]):return np.nan,-1,np.nan,np.nan,0
 entry=op[ei]+sp_entry[ei] if side==1 else op[ei];risk=entry-stop if side==1 else stop-entry
 if not np.isfinite(risk) or risk<=0:return np.nan,-1,entry,risk,0
 target=entry+tp*risk if side==1 else entry-tp*risk;end=min(n,ei+maxh)
 for j in range(ei,end):
  if not bar_ok[j] or not np.isfinite(sp_exit[j]):continue
  if side==1:sl=lo[j]<=stop;hit=hi[j]>=target
  else:sl=hi[j]+sp_exit[j]>=stop;hit=lo[j]+sp_exit[j]<=target
  if sl:return -1.,j,entry,risk,1
  if hit:return float(tp),j,entry,risk,2
 j=end-1;close=cl[j] if side==1 else cl[j]+sp_exit[j]
 return ((close-entry)/risk if side==1 else (entry-close)/risk),j,entry,risk,3

def main():
 m1,bad=load();events=[];trades=[];cover=[]
 print('source_sha',sha(SRC),'rows',len(m1),'bad_ohlc',bad,flush=True)
 for tf,(rule,mins,minfrac,gap) in TF.items():
  if ONLY_TF and tf!=ONLY_TF:continue
  d=resample(m1,tf);atr=atr_series(d,gap);print('TF',tf,'bars',len(d),flush=True)
  for k in KS:
   pv=pivots(d,k,gap)
   if len(pv)<8:continue
   arr={c:d[c].to_numpy() for c in ['open','high','low','close','spread_entry','spread_exit','entry_ok','bar_ok']};nsetup=0
   for ci_idx in range(4,len(pv)):
    C=pv[ci_idx];candidates=[];p0,p1,A,B=pv[ci_idx-4:ci_idx];seq=[p0['type'],p1['type'],A['type'],B['type'],C['type']]
    if seq in ([0,1,0,1,0],[1,0,1,0,1]):
     direction=1 if seq[0]==0 else -1;impulse=(p1['price']-p0['price'])*direction;a_len=abs(A['price']-p1['price']);b_len=(B['price']-A['price'])*direction
     if impulse>0 and a_len>0 and b_len>0:
      b_retrace=b_len/a_len;atrB=atr[B['i']]
      if .236<=b_retrace<=.886 and np.isfinite(atrB) and atrB>0:candidates.append(('W2',p0,p1,A,B,C,direction,atrB,None))
    if ci_idx>=6:
     q0,q1,q2,q3=pv[ci_idx-6:ci_idx-2];A4,B4,C4=pv[ci_idx-2:ci_idx+1];seq4=[q0['type'],q1['type'],q2['type'],q3['type'],A4['type'],B4['type'],C4['type']]
     if seq4 in ([0,1,0,1,0,1,0],[1,0,1,0,1,0,1]):
      direction=1 if seq4[0]==0 else -1;w1=abs(q1['price']-q0['price']);w2=abs(q2['price']-q1['price']);w3=abs(q3['price']-q2['price']);w2r=w2/w1 if w1>0 else 99
      a4=abs(A4['price']-q3['price']);b4=(B4['price']-A4['price'])*direction;b4r=b4/a4 if a4>0 else 99;atrB=atr[B4['i']]
      w3ok=w3>=w1;no_overlap=(C4['price']>q1['price']) if direction==1 else (C4['price']<q1['price'])
      if w1>0 and a4>0 and b4>0 and .236<=w2r<1.0 and .236<=b4r<=.886 and w3ok and no_overlap and np.isfinite(atrB) and atrB>0:candidates.append(('W4',q2,q3,A4,B4,C4,direction,atrB,(q0,q1,q2,q3)))
    for wave,pstart,pend,A0,B0,C0,direction,atrB,prior in candidates:
     zones=overlap_zones(pstart['price'],pend['price'],A0['price'],B0['price'],atrB,direction)
     if not zones:continue
     c_atr=atr[C0['i']]
     if not np.isfinite(c_atr) or c_atr<=0:continue
     validz=[z for z in zones if z['zone_low']<=C0['price']<=z['zone_high']]
     if not validz:continue
     if wave=='W2':
      if (direction==1 and C0['price']<=pstart['price']) or (direction==-1 and C0['price']>=pstart['price']):continue
     else:
      q0,q1,q2,q3=prior
      if (direction==1 and C0['price']<=q1['price']) or (direction==-1 and C0['price']>=q1['price']):continue
     z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0];ei=C0['ci']+1
     if ei>=len(d):continue
     stops={'C_0.10ATR':C0['price']-direction*.10*c_atr,'C_0.25ATR':C0['price']-direction*.25*c_atr,'ZONE_EDGE_0.10ATR':(min(C0['price']-.10*c_atr,z['zone_low']-.10*c_atr) if direction==1 else max(C0['price']+.10*c_atr,z['zone_high']+.10*c_atr))}
     ev={'tf':tf,'pivot_k':k,'wave':wave,'direction':'UP' if direction==1 else 'DOWN','p0_time':str(pstart['time']),'p1_time':str(pend['time']),'A_time':str(A0['time']),'B_time':str(B0['time']),'C_time':str(C0['time']),'B_confirm_time':str(B0['confirm_time']),'C_confirm_time':str(C0['confirm_time']),'entry_time':str(d.index[ei]),'split':split(d.index[ei]),'p0':pstart['price'],'p1':pend['price'],'A':A0['price'],'B':B0['price'],'C':C0['price'],'wave_impulse_size':abs(pend['price']-pstart['price']),'A_size':abs(B0['price']-A0['price']),'B_retracement_of_A':abs(B0['price']-A0['price'])/max(abs(A0['price']-pend['price']),1e-12),'C_retracement_of_impulse':abs(pend['price']-C0['price'])/abs(pend['price']-pstart['price']),'retr_level':z['retr_level'],'ext_level':z['ext_level'],'retr_price':z['retr_price'],'ext_price':z['ext_price'],'zone_low':z['zone_low'],'zone_high':z['zone_high'],'zone_mid':z['zone_mid'],'zone_width':z['zone_width'],'zone_width_atr':z['zone_width']/c_atr,'center_gap_atr':z['center_gap_atr'],'tol_atr':z['tol_atr']}
     events.append(ev);nsetup+=1
     for sm,stop in stops.items():
      for tp in (1,2,3):
       r,xi,en,risk,reason=simulate(arr['open'],arr['high'],arr['low'],arr['close'],arr['spread_entry'],arr['spread_exit'],arr['entry_ok'],arr['bar_ok'],ei,direction,stop,tp,MAXH)
       if xi<0 or not np.isfinite(r):continue
       trades.append({**ev,'stop_model':sm,'tp_r':tp,'entry':float(en),'stop':float(stop),'target':float(en+direction*tp*risk),'risk_price':float(risk),'result_r':float(r),'exit_time':str(d.index[int(xi)]),'exit_reason':['TIME','SL','TP','TIME'][reason],'bars_held':int(xi)-ei+1})
   cover.append({'tf':tf,'pivot_k':k,'bars':len(d),'pivots':len(pv),'qualifying_confluence_setups':nsetup});print(' ',k,'pivots',len(pv),'signals',nsetup,'trades',len(trades),flush=True)
 ev=pd.DataFrame(events);tr=pd.DataFrame(trades);ev.to_csv(OUT/'confluence_events.csv',index=False);tr.to_csv(OUT/'trades.csv',index=False);pd.DataFrame(cover).to_csv(OUT/'coverage.csv',index=False)
 def aggregate(keys):
  rows=[]
  if len(tr)==0:return pd.DataFrame()
  for key,g in tr.groupby(keys,dropna=False):
   a=g.result_r.to_numpy(float);wins=a[a>0].sum();loss=-a[a<0].sum();sd=a.std(ddof=1) if len(a)>1 else np.nan
   rows.append(dict(zip(keys,key),n=len(a),win_rate=float((a>0).mean()),expectancy_r=float(a.mean()),ci95_low=float(a.mean()-1.96*sd/np.sqrt(len(a))) if len(a)>1 else np.nan,ci95_high=float(a.mean()+1.96*sd/np.sqrt(len(a))) if len(a)>1 else np.nan,profit_factor=float(wins/loss) if loss>0 else (np.inf if wins>0 else 0.),gross_win_r=float(wins),gross_loss_r=float(loss),sl_rate=float((g.exit_reason=='SL').mean()),tp_rate=float((g.exit_reason=='TP').mean()),time_exit_rate=float((g.exit_reason=='TIME').mean()),median_zone_width_atr=float(g.zone_width_atr.median())))
  return pd.DataFrame(rows)
 aggregate(['tf','wave','direction','stop_model','tp_r','split']).to_csv(OUT/'trade_summary.csv',index=False)
 aggregate(['tf','pivot_k','wave','direction','retr_level','ext_level','stop_model','tp_r','split']).to_csv(OUT/'trade_summary_by_fib_pair.csv',index=False)
 if len(ev):
  zsum=ev.groupby(['tf','pivot_k','wave','direction','retr_level','ext_level'],dropna=False).agg(n=('zone_mid','size'),median_zone_mid=('zone_mid','median'),median_zone_low=('zone_low','median'),median_zone_high=('zone_high','median'),median_width_atr=('zone_width_atr','median'),median_C_retr=('C_retracement_of_impulse','median'),median_gap_atr=('center_gap_atr','median')).reset_index()
 else:zsum=pd.DataFrame()
 zsum.to_csv(OUT/'fib_overlap_zone_summary.csv',index=False)
 if len(ev):ev.sort_values('entry_time').groupby(['tf','direction','wave'],as_index=False).tail(1).sort_values(['tf','direction','wave']).to_csv(OUT/'latest_historical_zones.csv',index=False)
 meta={'experiment':'LITEFINANCE_XAUUSD_ELLIOTT_FIB_CAUSAL_CONFLUENCE_V2','symbol':'LiteFinance XAUUSD_l','source_file':SRC.name,'source_sha256':sha(SRC),'raw_rows':3211071,'analysis_rows':len(m1),'quarantined_ohlc_gt_10':bad,'timeframes':list(TF),'pivot_strengths':KS,'retracement_levels':RETR,'extension_levels':EXT,'overlap_tolerance':f'±{TOL_ATR} ATR around each projected Fibonacci price; zone is intersection of Retracement and C-extension bands','wave2_definition':'P0-P1 impulse W1, then A-B-C correction; zone projected after B is confirmed using W1 retracement and C extension of A; trade only after confirmed C falls inside precomputed zone','wave4_definition':'validated W1-W3 impulse followed by A-B-C W4 correction; same precomputed retracement/extension overlap rule; W4 cannot overlap W1 territory','entry':'next timeframe bar open after C pivot confirmation','stops':['C_0.10ATR','C_0.25ATR','ZONE_EDGE_0.10ATR'],'targets_R':[1,2,3],'max_holding_bars':MAXH,'same_bar_policy':'SL first','spread':f'Bid OHLC plus historical spread points; 1 point assumed 0.01 USD; long entry pays spread; short exit pays spread; exit uses max spread within resampled bar; zero spread retained unless floor={SPREAD_FLOOR}; rows >455 points unavailable for execution','splits':{'DEV':'2016-2020','VAL':'2021-2022','OOS':'2023-2024'},'counts':{'signals':len(ev),'trade_rows':len(tr),'coverage_rows':len(cover)},'limitations':['Centered pivots are actionable only after k right-side bars; all entries occur after C confirmation.','Wave counts are mechanical Elliott approximations, not discretionary analyst labels.','Multiple pivot strengths and fib pairs overlap; event outcomes are not independent and not a portfolio simulation.','No commission, swap, session, news, daily loss, position concurrency or risk sizing.','Ask is approximated using historical spread points; no tick path/native Ask OHLC.','2023-2024 was used in earlier project research and is not a virgin lockbox.','Normal CI does not correct serial dependence or multiple testing.']}
 (OUT/'run_manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
 with open(OUT/'SHA256SUMS.txt','w') as f:
  for p in sorted(OUT.iterdir()):
   if p.is_file() and p.name!='SHA256SUMS.txt':f.write(f'{sha(p)}  {p.name}\n')
 print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':main()