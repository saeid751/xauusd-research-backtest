import sys
from pathlib import Path
import tempfile
sys.path.insert(0,str(Path(__file__).parent))
import numpy as np
import pandas as pd
import run_xauusd_method_sweep as r

def frame(n=500):
 rng=np.random.default_rng(3); c=2000+np.cumsum(rng.normal(0,.7,n)); o=np.r_[c[0],c[:-1]]
 h=np.maximum(c,o)+rng.random(n)*.4; l=np.minimum(c,o)-rng.random(n)*.4
 b=pd.DataFrame({'timestamp':pd.date_range('2026-01-05 12:00',periods=n,freq='min',tz='UTC'),'open':o,'high':h,'low':l,'close':c,'vol':rng.random(n)+1,'seg':np.zeros(n,dtype='int32'),'ns':pd.date_range('2026-01-05 12:00',periods=n,freq='min',tz='UTC').asi8})
 b['end']=b.ns+60*10**9
 b['atr']=pd.concat([b.high-b.low,(b.high-b.close.shift()).abs(),(b.low-b.close.shift()).abs()],axis=1).max(axis=1).rolling(14).mean()
 for n0 in (10,20,50): b['e'+str(n0)]=b.close.ewm(span=n0,adjust=False).mean()
 d=b.close.diff(); up=d.clip(lower=0).rolling(14).mean(); dn=(-d.clip(upper=0)).rolling(14).mean(); b['rsi']=100-100/(1+up/dn.replace(0,np.nan))
 b['z']=(b.close-b.close.rolling(50).mean())/b.close.rolling(50).std(); b['hi20']=b.high.shift().rolling(20).max(); b['lo20']=b.low.shift().rolling(20).min(); b['hi10']=b.high.shift().rolling(10).max(); b['lo10']=b.low.shift().rolling(10).min()
 b['body']=b.close-b.open; b['uw']=b.high-np.maximum(b.close,b.open); b['lw']=np.minimum(b.close,b.open)-b.low; b['prevhi']=b.high.shift(); b['prevlo']=b.low.shift(); b['prevop']=b.open.shift(); b['prevcl']=b.close.shift(); b['bbm']=b.close.rolling(20).mean(); sd=b.close.rolling(20).std(); b['bbu']=b.bbm+2*sd; b['bbd']=b.bbm-2*sd; b['macd']=b.close.ewm(span=12,adjust=False).mean()-b.close.ewm(span=26,adjust=False).mean(); b['macds']=b.macd.ewm(span=9,adjust=False).mean(); b['roc']=b.close.pct_change(10); b['stoch']=50.; b['cci']=0.; b['width']=(b.bbu-b.bbd)/b.bbm; b['widthq']=b.width.shift().rolling(100,min_periods=50).quantile(.2)
 return b

def test_all_rules_run():
 b=frame()
 for rule in set(r.IDS.values()):
  x=r.signal(rule,b); assert len(x)==len(b) and set(np.unique(x)).issubset({-1,0,1}),rule

def test_future_mutation_does_not_change_prior_donchian_signals():
 b=frame(300); a=r.signal('donchian',b); b.loc[200:,'high']+=500; b.loc[200:,'close']+=500; z=r.signal('donchian',b); assert np.array_equal(a[:200],z[:200])

def test_resampling_requires_complete_contiguous_minutes():
 ts=pd.date_range('2026-01-05 12:00',periods=30,freq='min',tz='UTC').delete([4,5]); n=len(ts); p=np.arange(n)+2000
 d=pd.DataFrame({'timestamp':ts,'ns':ts.asi8,'seg':0,'mopen':p,'mhigh':p+1,'mlow':p-1,'mclose':p+.2,'vol':1.})
 b=r.bars1(d,5); assert len(b)<len(ts)//5 and (b.end-b.ns).eq(5*60*10**9).all()


def test_rolling_features_restart_after_large_gap():
    n=60
    t1=pd.date_range('2026-01-05 12:00',periods=n,freq='min',tz='UTC')
    t2=pd.date_range('2026-03-05 12:00',periods=n,freq='min',tz='UTC')
    ts=t1.append(t2); px=np.r_[np.linspace(2000,2060,n),np.linspace(3000,3005,n)]
    d=pd.DataFrame({'timestamp':ts,'ns':ts.asi8,'seg':np.r_[np.zeros(n),np.ones(n)].astype('int32'),
      'mopen':px,'mhigh':px+1,'mlow':px-1,'mclose':px+.2,
      'bopen':px-.01,'bhigh':px+.99,'blow':px-1.01,'bclose':px+.19,
      'aopen':px+.01,'ahigh':px+1.01,'alow':px-.99,'aclose':px+.21,'vol':1.})
    b=r.bars1(d,1)
    assert np.isnan(b.atr.iloc[n])
    assert abs(float(b.e20.iloc[n])-float(b.close.iloc[n]))<1e-6


def test_zero_spread_base_and_spread_stress():
    base, stress15, stress20 = r.stress_returns(10.0, 0.4, 0.6, 2.0)
    assert base == 5.0
    assert stress15 == 4.625
    assert stress20 == 4.5
    zero_base, zero15, zero20 = r.stress_returns(10.0, 0.0, 0.0, 2.0)
    assert zero_base == zero15 == zero20 == 5.0


def test_v2_checksum_manifest_filename_is_supported():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "SHA256SUMS.txt").write_text(
            "abc123  year=2011/month=05/bid.parquet\\n"
            "def456  year=2011/month=05/ask.parquet\\n",
            encoding="utf-8",
        )
        got = r.read_sha_manifest(root)
        assert got == {
            "year=2011/month=05/bid.parquet": "abc123",
            "year=2011/month=05/ask.parquet": "def456",
        }
