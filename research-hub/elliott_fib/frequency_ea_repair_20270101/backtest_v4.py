import os, json, hashlib, warnings, glob, math
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')

ROOT = Path('C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd')
OUT = ROOT/'reports/freebuff/elliott_fib_frequency_ea_repair_20270101'
OUT.mkdir(parents=True, exist_ok=True)

ONLY_TF = os.environ.get('ONLY_TF','').strip()
TOL_ATR = float(os.environ.get('TOL_ATR','0.15'))
KS = [int(x) for x in os.environ.get('KS','3,5,10,20').split(',')]

TF={'M1':('1min',1,.60,5),'M5':('5min',5,.60,15),'M15':('15min',15,.60,45),'M30':('30min',30,.60,90),
    'H1':('1h',60,.60,180),'H2':('2h',120,.60,360),'H4':('4h',240,.50,720),
    'H6':('6h',360,.50,1080),'H8':('8h',480,.50,1440),'H12':('12h',720,.50,2160),
    'D1':('1D',1440,.50,4320),'W1':('W-MON',10080,.35,30240),'MN1':('MS',43200,.30,129600)}
RETR=[.382,.5,.618,.786]; EXT=[1.,1.272,1.618,2.0,2.618]; MAXH=200

def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def load_m1():
    files = sorted(glob.glob('C:/Users/kbpl7/AppData/Local/Temp/scratchpad/lite_m1/raw/M1/M1_*.csv'))
    sel=[]
    for fp in files:
        name=Path(fp).name
        parts=name.replace('M1_','').replace('.csv','').split('_')
        if len(parts)!=2: continue
        y=int(parts[0])
        if y<2016 or y>2024: continue
        sel.append(fp)
    dfs=[]
    for fp in sel:
        d=pd.read_csv(fp); dfs.append(d)
    d=pd.concat(dfs,ignore_index=True)
    d['time']=pd.to_datetime(d['time'],unit='s',utc=True)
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
    window=2*k+1
    mh=pd.Series(h).rolling(window,center=True,min_periods=window).max().to_numpy()
    ml=pd.Series(l).rolling(window,center=True,min_periods=window).min().to_numpy()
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

def split_label(t):
    y=t.year
    if y<=2022: return 'DEV_2016_2022' if y>=2016 else 'PRE'
    if y<=2024: return 'VAL_2023_2024'
    return 'LOCKBOX_2025_2026'

def overlap_zones(p0,p1,A,B,atr,direction,levels_r=RETR,levels_e=EXT):
    L=abs(p1-p0);tol=max(TOL_ATR*atr,.005*L);out=[]
    for rr in levels_r:
        rp=p1-direction*L*rr
        for ee in levels_e:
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
    for j in range(ei+1,end):  # deferred: skip entry bar for TP/SL trigger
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
    tar='C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd/litefinance_transfer_staging/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz'
    print('tar_sha',sha_file(tar),flush=True)
    events=[]; trades=[]; cover=[]; fib_freq=[]; clusters=[]
    for tf,(rule,mins,minfrac,gap) in TF.items():
        if ONLY_TF and tf!=ONLY_TF: continue
        d=resample(m1,tf); atr=atr_series(d,gap); print('TF',tf,'bars',len(d),flush=True)
        for k in KS:
            pv=pivots(d,k,gap)
            if len(pv)<8:
                cover.append({'tf':tf,'pivot_k':k,'bars':len(d),'pivots':len(pv),'qualifying_confluence_setups':0}); continue
            arr={c:d[c].to_numpy() for c in ['open','high','low','close','spread_entry','spread_exit','entry_ok','bar_ok']}
            nsetup=0
            def record_setup(wave,direction,piv_seq_indices,ci_idx,C,p0,p1,A,B,zones_valid,z,c_atr,b_retrace,extra):
                nonlocal nsetup
                # structural stop: at p0 (wave origin) with 0.10 ATR buffer
                stop_struct = p0['price'] - direction*0.10*c_atr
                # tight stop at C
                stop_tight = C['price'] - direction*0.10*c_atr
                ev={
                    'tf':tf,'pivot_k':k,'wave':wave,'direction':'UP' if direction==1 else 'DOWN',
                    'p0_time':str(p0['time']),'p1_time':str(p1['time']),'A_time':str(A['time']),'B_time':str(B['time']),'C_time':str(C['time']),
                    'B_confirm_time':str(B['confirm_time']),'C_confirm_time':str(C['confirm_time']),
                    'entry_time':str(d.index[C['ci']+1]) if C['ci']+1<len(d) else '',
                    'split':split_label(d.index[C['ci']+1]) if C['ci']+1<len(d) else '',
                    'p0':p0['price'],'p1':p1['price'],'A':A['price'],'B':B['price'],'C':C['price'],
                    'retr_level':z['retr_level'],'ext_level':z['ext_level'],'retr_price':z['retr_price'],'ext_price':z['ext_price'],
                    'zone_low':z['zone_low'],'zone_high':z['zone_high'],'zone_mid':z['zone_mid'],'zone_width':z['zone_width'],
                    'zone_width_atr':z['zone_width']/c_atr,'center_gap_atr':z['center_gap_atr'],'tol_atr':z['tol_atr'],
                    'B_retracement_of_A':b_retrace,
                }
                ev.update(extra)
                events.append(ev); nsetup+=1
                # record all overlapping (retr,ext) pairs for this setup
                all_pairs=[zz for zz in zones_valid]
                retr_levels=sorted(set(zz['retr_level'] for zz in all_pairs))
                ext_levels=sorted(set(zz['ext_level'] for zz in all_pairs))
                distinct_levels=retr_levels+ext_levels
                if len(distinct_levels)>=3 and len(retr_levels)>=1 and len(ext_levels)>=1:
                    clusters.append({
                        'tf':tf,'pivot_k':k,'wave':wave,'direction':'UP' if direction==1 else 'DOWN',
                        'C_time':str(C['time']),'entry_time':ev['entry_time'],'split':ev['split'],
                        'n_levels':len(distinct_levels),'retr_levels':','.join(str(x) for x in retr_levels),
                        'ext_levels':','.join(str(x) for x in ext_levels),'all_levels':','.join(str(x) for x in distinct_levels),
                        'zone_low':z['zone_low'],'zone_high':z['zone_high'],'zone_mid':z['zone_mid'],
                        'zone_width_atr':z['zone_width']/c_atr,
                    })
                # fib frequency: count each distinct ratio level in this setup
                for rl in retr_levels:
                    fib_freq.append({'tf':tf,'pivot_k':k,'wave':wave,'direction':'UP' if direction==1 else 'DOWN',
                                     'family':'retracement','level':rl,'C_time':str(C['time'])})
                for el in ext_levels:
                    fib_freq.append({'tf':tf,'pivot_k':k,'wave':wave,'direction':'UP' if direction==1 else 'DOWN',
                                     'family':'extension','level':el,'C_time':str(C['time'])})
                ei=C['ci']+1
                if ei<len(d):
                    for sm,stop in [('C_0.10ATR',stop_tight),('STRUCTURAL_P0',stop_struct)]:
                        for tp in (1,2,3):
                            r,xi,en,risk,reason=simulate(arr['open'],arr['high'],arr['low'],arr['close'],arr['spread_entry'],arr['spread_exit'],arr['entry_ok'],arr['bar_ok'],ei,direction,stop,tp,MAXH)
                            if xi<0 or not np.isfinite(r): continue
                            trades.append({**ev,'stop_model':sm,'tp_r':tp,'entry':float(en),'stop':float(stop),
                                'target':float(en+direction*tp*risk),'risk_price':float(risk),'result_r':float(r),
                                'exit_time':str(d.index[int(xi)]),'exit_reason':['TIME','SL','TP','TIME'][reason],'bars_held':int(xi)-ei+1})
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
                            zones=overlap_zones(p0['price'],p1['price'],A['price'],B['price'],atrB,direction)
                            if zones:
                                c_atr=atr[C['i']]
                                if np.isfinite(c_atr) and c_atr>0:
                                    validz=[z for z in zones if z['zone_low']<=C['price']<=z['zone_high']]
                                    if validz:
                                        if not ((direction==1 and C['price']<=p0['price']) or (direction==-1 and C['price']>=p0['price'])):
                                            z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0]
                                            if C['ci']+1<len(d):
                                                record_setup('W2',direction,None,ci_idx,C,p0,p1,A,B,validz,z,c_atr,b_retrace,{})
            # W4
            for ci_idx in range(6,len(pv)):
                C=pv[ci_idx]; q0,q1,q2,q3=pv[ci_idx-6:ci_idx-2]; A4,B4=pv[ci_idx-2:ci_idx]
                seq4=[q0['type'],q1['type'],q2['type'],q3['type'],A4['type'],B4['type'],C['type']]
                if seq4 in ([0,1,0,1,0,1,0],[1,0,1,0,1,0,1]):
                    direction=1 if seq4[0]==0 else -1
                    w1=abs(q1['price']-q0['price']); w2=abs(q2['price']-q1['price']); w3=abs(q3['price']-q2['price'])
                    a4=abs(A4['price']-q3['price']); b4=(B4['price']-A4['price'])*direction; b4r=b4/a4 if a4>0 else 99
                    w2r=w2/w1 if w1>0 else 99; atrB=atr[B4['i']]
                    w3ok=w3>=w1; no_overlap=(C['price']>q1['price']) if direction==1 else (C['price']<q1['price'])
                    if w1>0 and a4>0 and b4>0 and .236<=w2r<1.0 and .236<=b4r<=.886 and w3ok and no_overlap and np.isfinite(atrB) and atrB>0:
                        zones=overlap_zones(q2['price'],q3['price'],A4['price'],B4['price'],atrB,direction)
                        if zones:
                            c_atr=atr[C['i']]
                            if np.isfinite(c_atr) and c_atr>0:
                                validz=[z for z in zones if z['zone_low']<=C['price']<=z['zone_high']]
                                if validz:
                                    if not ((direction==1 and C['price']<=q1['price']) or (direction==-1 and C['price']>=q1['price'])):
                                        z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0]
                                        if C['ci']+1<len(d):
                                            record_setup('W4',direction,None,ci_idx,C,q2,q3,A4,B4,validz,z,c_atr,b4r,{'w2_retracement':w2r})
            # ABC-C: C-wave extension (C length >= 1.0 * A length) after impulse, entry at C
            for ci_idx in range(4,len(pv)):
                C=pv[ci_idx]; p0,p1,A,B=pv[ci_idx-4:ci_idx]
                seq=[p0['type'],p1['type'],A['type'],B['type'],C['type']]
                if seq in ([0,1,0,1,0],[1,0,1,0,1]):
                    direction=1 if seq[0]==0 else -1
                    impulse=(p1['price']-p0['price'])*direction; a_len=abs(A['price']-p1['price']); c_len=abs(C['price']-B['price'])
                    if impulse>0 and a_len>0 and c_len>0:
                        c_ratio=c_len/a_len
                        if c_ratio>=1.0:  # extended C
                            b_retrace=a_len/abs(p1['price']-p0['price']) if abs(p1['price']-p0['price'])>0 else 99
                            atrB=atr[B['i']]
                            if np.isfinite(atrB) and atrB>0:
                                zones=overlap_zones(p0['price'],p1['price'],A['price'],B['price'],atrB,direction)
                                if zones:
                                    c_atr=atr[C['i']]
                                    if np.isfinite(c_atr) and c_atr>0:
                                        validz=[z for z in zones if z['zone_low']<=C['price']<=z['zone_high']]
                                        if validz:
                                            if not ((direction==1 and C['price']<=p0['price']) or (direction==-1 and C['price']>=p0['price'])):
                                                z=sorted(validz,key=lambda x:(x['zone_width']/c_atr,x['center_gap_atr']))[0]
                                                if C['ci']+1<len(d):
                                                    record_setup('ABC-C',direction,None,ci_idx,C,p0,p1,A,B,validz,z,c_atr,c_ratio,{'C_to_A_ratio':c_ratio})
            cover.append({'tf':tf,'pivot_k':k,'bars':len(d),'pivots':len(pv),'qualifying_confluence_setups':nsetup})
            print(' ',k,'pivots',len(pv),'signals',nsetup,'trades',len(trades),flush=True)
    ev=pd.DataFrame(events); tr=pd.DataFrame(trades)
    ev.to_csv(OUT/'confluence_events.csv',index=False)
    tr.to_csv(OUT/'trades.csv',index=False)
    pd.DataFrame(cover).to_csv(OUT/'coverage.csv',index=False)
    pd.DataFrame(fib_freq).to_csv(OUT/'fib_frequency.csv',index=False)
    pd.DataFrame(clusters).to_csv(OUT/'overlap_clusters.csv',index=False)
    # frequency summary
    if len(fib_freq):
        ff=pd.DataFrame(fib_freq)
        fsum=ff.groupby(['wave','direction','family','level']).size().reset_index(name='count')
        fsum=fsum.sort_values(['wave','direction','family','count'],ascending=[True,True,True,False])
        fsum.to_csv(OUT/'fib_frequency_summary.csv',index=False)
    # cluster summary
    if len(clusters):
        cs=pd.DataFrame(clusters)
        csum=cs.groupby(['wave','direction']).agg(n_clusters=('n_levels','size'),avg_levels=('n_levels','mean')).reset_index()
        csum.to_csv(OUT/'cluster_summary.csv',index=False)
    # trade summary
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
    # per-setup evaluation: expectancy by cluster size? cluster trades identified by event presence in clusters
    # stats tests
    stats_rows=[]
    if len(tr):
        for (wave,direction,stop_model,tp_r,split),g in tr.groupby(['wave','direction','stop_model','tp_r','split']):
            a=g.result_r.to_numpy(float)
            n=len(a)
            if n<2: continue
            mean=a.mean(); sd=a.std(ddof=1)
            se=sd/math.sqrt(n)
            # t-stat vs 0
            tstat=mean/se if se>0 else np.nan
            # two-sided p approx via normal (n large-ish) using erf
            from math import erf
            pval=2*(1-0.5*(1+erf(abs(tstat)/math.sqrt(2)))) if np.isfinite(tstat) else np.nan
            # win rate binomial test vs 0.5 (normal approx)
            wins=int((a>0).sum())
            p_wr=2*(1-0.5*(1+erf(abs(wins-n*0.5)/(math.sqrt(n*0.25)*math.sqrt(2))))) if n>0 else np.nan
            # bootstrap CI for mean (1000 resamples)
            rng=np.random.default_rng(42)
            boots=np.array([rng.choice(a,size=n,replace=True).mean() for _ in range(1000)])
            ci_lo=float(np.percentile(boots,2.5)); ci_hi=float(np.percentile(boots,97.5))
            stats_rows.append({'wave':wave,'direction':direction,'stop_model':stop_model,'tp_r':tp_r,'split':split,
                'n':n,'mean_r':mean,'sd_r':sd,'t_stat':tstat,'p_value_t':pval,'win_rate':wins/n,
                'p_value_wr':p_wr,'ci_lo':ci_lo,'ci_hi':ci_hi})
    pd.DataFrame(stats_rows).to_csv(OUT/'stats_tests.csv',index=False)
    # manifest
    meta={'experiment':'ELLIOTT_FIB_FREQUENCY_EA_REPAIR_20270101','task_id':'ELLIOTT_FIB_FREQUENCY_EA_REPAIR_20270101',
          'symbol':'LiteFinance XAUUSD_l (MT5 export, gold 1)','source':'litefinance_transfer_staging/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz',
          'tar_sha':sha_file(tar),'timeframes':list(TF),'pivot_strengths':KS,'tol_atr':TOL_ATR,
          'splits':{'DEV':'2016-2022','VAL':'2023-2024','LOCKBOX':'2025-2026 (excluded)'},
          'counts':{'signals':len(ev),'trade_rows':len(tr),'coverage_rows':len(cover),
                    'fib_freq_rows':len(fib_freq),'cluster_rows':len(clusters)}}
    (OUT/'run_manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
    with open(OUT/'SHA256SUMS.txt','w',newline='\n') as f:
        for p in sorted(OUT.iterdir()):
            if p.is_file() and p.name!='SHA256SUMS.txt':
                f.write(f'{sha_file(p)}  {p.name}\n')
    print(json.dumps(meta,ensure_ascii=False,indent=2))

if __name__=='__main__': main()