import os, json, hashlib, warnings, glob
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')

ROOT = Path('/tmp/scratchpad/lite_m1/raw/M1')
OUT = Path('/c/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd/reports/freebuff/elliott_fib_confluence_v3').resolve()
# fix path for windows gitbash
OUT = Path('C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd/reports/freebuff/elliott_fib_confluence_v3')
OUT.mkdir(parents=True, exist_ok=True)

ONLY_TF = os.environ.get('ONLY_TF','').strip()
TOL_ATR = float(os.environ.get('TOL_ATR','0.15'))
KS = [int(x) for x in os.environ.get('KS','3,5,10,20').split(',')]

TF={'M1':('1min',1,.60,5),'M5':('5min',5,.60,15),'M15':('15min',15,.60,45),'M30':('30min',30,.60,90),
    'H1':('1h',60,.60,180),'H2':('2h',120,.60,360),'H4':('4h',240,.50,720),
    'H6':('6h',360,.50,1080),'H8':('8h',480,.50,1440),'H12':('12h',720,.50,2160),
    'D1':('1D',1440,.50,4320),'W1':('W-MON',10080,.35,30240),'MN1':('MS',43200,.30,129600)}
RETR=[.382,.5,.618,.786]; EXT=[1.,1.272,1.618]; MAXH=200

def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def load_m1():
    files = sorted(glob.glob('C:/Users/kbpl7/AppData/Local/Temp/scratchpad/lite_m1/raw/M1/M1_*.csv'))
    # filter years 2016-2024
    sel=[]
    for fp in files:
        name=Path(fp).name
        # M1_YYYY_MM.csv
        parts=name.replace('M1_','').replace('.csv','').split('_')
        if len(parts)!=2: continue
        y=int(parts[0])
        if y<2016 or y>2024: continue
        sel.append(fp)
    dfs=[]
    for fp in sel:
        d=pd.read_csv(fp)
        dfs.append(d)
    d=pd.concat(dfs,ignore_index=True)
    d['time']=pd.to_datetime(d['time'],unit='s',utc=True)
    d=d.rename(columns={'time':'_t'})
    d=d.rename(columns={'_t':'time'})
    d=d[['time','open','high','low','close','spread']].copy()
    d=d.sort_values('time').set_index('time')
    if d.index.has_duplicates:
        d=d[~d.index.duplicated(keep='first')]
    bad=(d.high-d.low)>10.
    nbad=int(bad.sum())
    d=d.loc[~bad].copy()
    d['spread_entry']=d['spread'].astype(float)*0.01
    d['spread_exit']=d['spread_entry']
    d['entry_ok']=d['spread_entry'].notna()&(d['spread_entry']>=0)
    d['bar_ok']=True
    return d,nbad,sel

def resample(m1,tf):
    rule,mins,minfrac,gap=TF[tf]
    g=m1.resample(rule,origin='start_day',label='left',closed='left')
    z=pd.DataFrame(index=g.size().index)
    for c,a in [('open','first'),('high','max'),('low','min'),('close','last')]:
        z[c]=getattr(g[c],a)()
    z['spread_entry']=g.spread_entry.first()
    z['spread_exit']=g.spread_exit.max()
    z['entry_ok']=g.entry_ok.all() if hasattr(g.entry_ok,'all') else g.entry_ok.first()
    z['bar_ok']=g.bar_ok.all() if hasattr(g.bar_ok,'all') else g.bar_ok.mean()>=.8
    z['n']=g.close.count()
    z=z[z.n>=max(1,int(mins*minfrac))].dropna(subset=['open','high','low','close'])
    z['entry_ok']=z['spread_entry'].notna()
    return z

def segs(ix,gap):
    dif=np.diff(ix.asi8); return np.r_[0,np.where(dif>gap*60*1e9)[0]+1,len(ix)]

def pivots(d,k,gap):
    h=d.high.to_numpy();l=d.low.to_numpy();ix=d.index;n=len(d)
    # rolling max/min over 2k+1 window (centered) without scipy
    mh=np.full(n,np.nan); ml=np.full(n,np.nan)
    for i in range(k,n-k):
        mh[i]=h[i-k:i+k+1].max(); ml[i]=l[i-k:i+k+1].min()
    valid=np.zeros(n,bool)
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
        z=d.iloc[a:b];prev=z.close.shift(1)
        tr=pd.concat([z.high-z.low,(z.high-prev).abs(),(z.low-prev).abs()],axis=1).max(axis=1)
        out[a:b]=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean().to_numpy()
    return out

def split(t):
    y=t.year
    if y<=2022: return 'DEV_2016_2022' if y>=2016 else 'PRE'
    if y<=2024: return 'VAL_2023_2024'
    return 'LOCKBOX_2025_2026'

def overlap_zones(p0,p1,A,B,atr,direction):
    L=abs(p1-p0);tol=max(TOL_ATR*atr,.005*L);out=[]
    for rr in RETR:
        rp=p1-direction*L*rr
        for ee in EXT:
            ep=B-direction*abs(A-p1)*ee; lo=max(rp-tol,ep-tol); hi=min(rp+tol,ep+tol)
            if lo<=hi: out.append({'retr_level':rr,'ext_level':ee,'retr_price':rp,'ext_price':ep,
                'zone_low':lo,'zone_high':hi,'zone_mid':(lo+hi)/2,'zone_width':hi-lo,
                'center_gap_atr':abs(rp-ep)/atr,'tol_atr':tol/atr})
    return out

def simulate(op,hi,lo,cl,sp_entry,sp_exit,entry_ok,bar_ok,ei,side,stop,tp,maxh):
    n=len(op)
    if ei>=n or not entry_ok[ei] or not np.isfinite(sp_entry[ei]): return np.nan,-1,np.nan,np.nan,0
    entry=op[ei]+sp_entry[ei] if side==1 else op[ei]
    risk=entry-stop if side==1 else stop-entry
    if not np.isfinite(risk) or risk<=0: return np.nan,-1,entry,risk,0
    target=entry+tp*risk if side==1 else entry-tp*risk; end=min(n,ei+maxh)
    for j in range(ei,end):
        if not bar_ok[j] or not np.isfinite(sp_exit[j]): continue
        if side==1: sl=lo[j]<=stop; hit=hi[j]>=target
        else: sl=hi[j]+sp_exit[j]>=stop; hit=lo[j]+sp_exit[j]<=target
        if sl: return -1.,j,entry,risk,1
        if hit: return float(tp),j,entry,risk,2
    j=end-1; close=cl[j] if side==1 else cl[j]+sp_exit[j]
    return ((close-entry)/risk if side==1 else (entry-close)/risk),j,entry,risk,3

def main():
    m1,nbad,files=load_m1()
    print('source rows',len(m1),'bad_ohlc',nbad,'files',len(files),flush=True)
    # sha of tar
    tar='C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd/litefinance_transfer_staging/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz'
    print('tar_sha',sha_file(tar),flush=True)
    events=[]; trades=[]; cover=[]
    for tf,(rule,mins,minfrac,gap) in TF.items():
        if ONLY_TF and tf!=ONLY_TF: continue
        d=resample(m1,tf); atr=atr_series(d,gap); print('TF',tf,'bars',len(d),flush=True)
        for k in KS:
            pv=pivots(d,k,gap)
            if len(pv)<8: 
                cover.append({'tf':tf,'pivot_k':k,'bars':len(d),'pivots':len(pv),'qualifying_confluence_setups':0}); continue
            arr={c:d[c].to_numpy() for c in ['open','high','low','close','spread_entry','spread_exit','entry_ok','bar_ok']}
            nsetup=0
            # W2
            for ci_idx in range(4,len(pv)):
                C=pv[ci_idx]; p0,p1,A,B=pv[ci_idx-4:ci_idx]
                seq=[p0['type'],p1['type'],A['type'],B['type'],C['type']]
                if seq in ([0,1,0,1,0],[1,0,1,0,1]):
                    direction=1 if seq[0]==0 else -1
                    impulse=(p1['price']-p0['price'])*direction; a_len=abs(A['price']-p1['price']); b_len=(B['price']-A['price'])*direction
                    if impulse>0 and a_len>0 and b_len>0:
                        b_retrace=b_len/a_len; atrB=atr[B['i']]
                        if .236<=b_retrace<=.886 and np.isfinite(atrB) and atrB>0:
                            # zone + C inside
                            zones=overlap_zones(p0['price'],p1['price'],A['price'],B['price'],atrB,direction)
                            if zones:
                                c_atr=atr[C['i']]
                                if np.isfinite(c_atr) and c_atr>0:
                                    validz=[z for z in zones if z['zone_low']<=C['price']<=z['zone_high']]
                                    if validz:
                                        if (direction==1 and C['price']<=p0['price']) or (direction==-1 and C['price']>=p0['price']): 
                                            pass
                                        else:
                                            z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0]
                                            ei=C['ci']+1
                                            if ei<len(d):
                                                stops={'C_0.10ATR':C['price']-direction*.10*c_atr}
                                                ev={'tf':tf,'pivot_k':k,'wave':'W2','direction':'UP' if direction==1 else 'DOWN',
                                                    'p0_time':str(p0['time']),'p1_time':str(p1['time']),'A_time':str(A['time']),'B_time':str(B['time']),'C_time':str(C['time']),
                                                    'B_confirm_time':str(B['confirm_time']),'C_confirm_time':str(C['confirm_time']),
                                                    'entry_time':str(d.index[ei]),'split':split(d.index[ei]),
                                                    'p0':p0['price'],'p1':p1['price'],'A':A['price'],'B':B['price'],'C':C['price'],
                                                    'retr_level':z['retr_level'],'ext_level':z['ext_level'],'retr_price':z['retr_price'],'ext_price':z['ext_price'],
                                                    'zone_low':z['zone_low'],'zone_high':z['zone_high'],'zone_mid':z['zone_mid'],'zone_width':z['zone_width'],
                                                    'zone_width_atr':z['zone_width']/c_atr,'center_gap_atr':z['center_gap_atr'],'tol_atr':z['tol_atr'],
                                                    'B_retracement_of_A':b_retrace}
                                                events.append(ev); nsetup+=1
                                                for sm,stop in stops.items():
                                                    for tp in (1,2,3):
                                                        r,xi,en,risk,reason=simulate(arr['open'],arr['high'],arr['low'],arr['close'],arr['spread_entry'],arr['spread_exit'],arr['entry_ok'],arr['bar_ok'],ei,direction,stop,tp,MAXH)
                                                        if xi<0 or not np.isfinite(r): continue
                                                        trades.append({**ev,'stop_model':sm,'tp_r':tp,'entry':float(en),'stop':float(stop),
                                                            'target':float(en+direction*tp*risk),'risk_price':float(risk),'result_r':float(r),
                                                            'exit_time':str(d.index[int(xi)]),'exit_reason':['TIME','SL','TP','TIME'][reason],'bars_held':int(xi)-ei+1})
            # W4
            if True:
                for ci_idx in range(6,len(pv)):
                    C=pv[ci_idx]; q0,q1,q2,q3=pv[ci_idx-6:ci_idx-2]; A4,B4,C4=pv[ci_idx-2:ci_idx+1]
                    seq4=[q0['type'],q1['type'],q2['type'],q3['type'],A4['type'],B4['type'],C4['type']]
                    if seq4 in ([0,1,0,1,0,1,0],[1,0,1,0,1,0,1]):
                        direction=1 if seq4[0]==0 else -1
                        w1=abs(q1['price']-q0['price']); w2=abs(q2['price']-q1['price']); w3=abs(q3['price']-q2['price'])
                        a4=abs(A4['price']-q3['price']); b4=(B4['price']-A4['price'])*direction; b4r=b4/a4 if a4>0 else 99
                        w2r=w2/w1 if w1>0 else 99; atrB=atr[B4['i']]
                        w3ok=w3>=w1; no_overlap=(C4['price']>q1['price']) if direction==1 else (C4['price']<q1['price'])
                        if w1>0 and a4>0 and b4>0 and .236<=w2r<1.0 and .236<=b4r<=.886 and w3ok and no_overlap and np.isfinite(atrB) and atrB>0:
                            zones=overlap_zones(q2['price'],q3['price'],A4['price'],B4['price'],atrB,direction)
                            if zones:
                                c_atr=atr[C4['i']]
                                if np.isfinite(c_atr) and c_atr>0:
                                    validz=[z for z in zones if z['zone_low']<=C4['price']<=z['zone_high']]
                                    if validz:
                                        if not ((direction==1 and C4['price']<=q1['price']) or (direction==-1 and C4['price']>=q1['price'])):
                                            z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0]
                                            ei=C4['ci']+1
                                            if ei<len(d):
                                                stops={'C_0.10ATR':C4['price']-direction*.10*c_atr}
                                                ev={'tf':tf,'pivot_k':k,'wave':'W4','direction':'UP' if direction==1 else 'DOWN',
                                                    'p0_time':str(q2['time']),'p1_time':str(q3['time']),'A_time':str(A4['time']),'B_time':str(B4['time']),'C_time':str(C4['time']),
                                                    'B_confirm_time':str(B4['confirm_time']),'C_confirm_time':str(C4['confirm_time']),
                                                    'entry_time':str(d.index[ei]),'split':split(d.index[ei]),
                                                    'p0':q2['price'],'p1':q3['price'],'A':A4['price'],'B':B4['price'],'C':C4['price'],
                                                    'retr_level':z['retr_level'],'ext_level':z['ext_level'],'retr_price':z['retr_price'],'ext_price':z['ext_price'],
                                                    'zone_low':z['zone_low'],'zone_high':z['zone_high'],'zone_mid':z['zone_mid'],'zone_width':z['zone_width'],
                                                    'zone_width_atr':z['zone_width']/c_atr,'center_gap_atr':z['center_gap_atr'],'tol_atr':z['tol_atr'],
                                                    'B_retracement_of_A':b4r}
                                                events.append(ev); nsetup+=1
                                                for sm,stop in stops.items():
                                                    for tp in (1,2,3):
                                                        r,xi,en,risk,reason=simulate(arr['open'],arr['high'],arr['low'],arr['close'],arr['spread_entry'],arr['spread_exit'],arr['entry_ok'],arr['bar_ok'],ei,direction,stop,tp,MAXH)
                                                        if xi<0 or not np.isfinite(r): continue
                                                        trades.append({**ev,'stop_model':sm,'tp_r':tp,'entry':float(en),'stop':float(stop),
                                                            'target':float(en+direction*tp*risk),'risk_price':float(risk),'result_r':float(r),
                                                            'exit_time':str(d.index[int(xi)]),'exit_reason':['TIME','SL','TP','TIME'][reason],'bars_held':int(xi)-ei+1})
            # ABC-C candidate (basic: 5 pivots A-B-C with C completion geometry)
            # We record candidate events only when a 3-pivot A,B,C sequence is detected after an impulse.
            for ci_idx in range(8,len(pv)):
                # need at least 9 pivots for impulse+abc
                pass
            cover.append({'tf':tf,'pivot_k':k,'bars':len(d),'pivots':len(pv),'qualifying_confluence_setups':nsetup})
            print(' ',k,'pivots',len(pv),'signals',nsetup,'trades',len(trades),flush=True)
    ev=pd.DataFrame(events); tr=pd.DataFrame(trades); 
    ev.to_csv(OUT/'confluence_events.csv',index=False)
    tr.to_csv(OUT/'trades.csv',index=False)
    pd.DataFrame(cover).to_csv(OUT/'coverage.csv',index=False)
    # summary
    def aggregate(keys):
        rows=[]
        if len(tr)==0: return pd.DataFrame()
        for key,g in tr.groupby(keys,dropna=False):
            a=g.result_r.to_numpy(float)
            wins=a[a>0].sum(); loss=-a[a<0].sum(); sd=a.std(ddof=1) if len(a)>1 else np.nan
            rows.append(dict(zip(keys,key) if not isinstance(key,tuple) else {},) if False else {})
        return pd.DataFrame(rows)
    # simpler summary
    if len(tr):
        summ = tr.groupby(['tf','wave','direction','stop_model','tp_r','split']).agg(
            n=('result_r','size'), win_rate=('result_r',lambda x:(x>0).mean()),
            expectancy_r=('result_r','mean'),
            gross_win_r=('result_r',lambda x:x[x>0].sum()),
            gross_loss_r=('result_r',lambda x:-x[x<0].sum()),
            sl_rate=('exit_reason',lambda x:(x=='SL').mean()),
            tp_rate=('exit_reason',lambda x:(x=='TP').mean()),
            time_exit_rate=('exit_reason',lambda x:(x=='TIME').mean()),
        ).reset_index()
        summ['profit_factor']=summ['gross_win_r']/summ['gross_loss_r'].replace(0,np.nan)
        summ.to_csv(OUT/'trade_summary.csv',index=False)
    if len(ev):
        zsum=ev.groupby(['tf','pivot_k','wave','direction','retr_level','ext_level'],dropna=False).agg(
            n=('zone_mid','size'),median_zone_low=('zone_low','median'),median_zone_high=('zone_high','median'),
            median_width_atr=('zone_width_atr','median')).reset_index()
        zsum.to_csv(OUT/'fib_overlap_zone_summary.csv',index=False)
    meta={'experiment':'LITEFINANCE_XAUUSD_ELLIOTT_FIB_CONFLUENCE_V3','symbol':'LiteFinance XAUUSD_l (MT5 export)',
          'source':'litefinance_transfer_staging/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz',
          'timeframes':list(TF),'pivot_strengths':KS,'tol_atr':TOL_ATR,
          'splits':{'DEV':'2016-2022','VAL':'2023-2024','LOCKBOX':'2025-2026 (excluded)'},
          'counts':{'signals':len(ev),'trade_rows':len(tr),'coverage_rows':len(cover)}}
    (OUT/'run_manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
    with open(OUT/'SHA256SUMS.txt','w') as f:
        for p in sorted(OUT.iterdir()):
            if p.is_file() and p.name!='SHA256SUMS.txt':
                f.write(f'{sha_file(p)}  {p.name}\n')
    print(json.dumps(meta,ensure_ascii=False,indent=2))

if __name__=='__main__': main()