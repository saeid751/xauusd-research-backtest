import numpy as np
import pandas as pd

from scripts.path_a.run_metafibo_nds_supplemental import (
    FAMILIES, _nds_signals, _trade_qa, self_test
)

def _synthetic_m5(n=700):
    rng=np.random.default_rng(42)
    idx=pd.date_range("2020-01-01",periods=n,freq="5min",tz="UTC")
    steps=rng.normal(0,0.35,n)+0.03*np.sin(np.arange(n)/18)
    close=2000+np.cumsum(steps)
    op=np.r_[close[0],close[:-1]]
    hi=np.maximum(op,close)+rng.uniform(0.02,0.3,n)
    lo=np.minimum(op,close)-rng.uniform(0.02,0.3,n)
    return pd.DataFrame({"open":op,"high":hi,"low":lo,"close":close},index=idx)

def test_public_indicator_vector_parity():
    self_test()

def test_nds_proxy_signals_are_prefix_causal():
    bars=_synthetic_m5()
    cut=500
    full=_nds_signals(bars)
    prefix=_nds_signals(bars.iloc[:cut])
    for family in full:
        f=[(x["i"],x["direction"],round(x["stop"],9),round(x["atr"],9)) for x in full[family] if x["i"]<cut]
        p=[(x["i"],x["direction"],round(x["stop"],9),round(x["atr"],9)) for x in prefix[family]]
        assert f==p, family

def test_trade_qa_accepts_next_m1_bar_at_confirmation_boundary():
    trade={
      "family":"test","target_r":1.0,"split":"DEV","new_york_day":"2020-01-01",
      "signal_close_time_utc":"2020-01-01T08:00:00+00:00",
      "entry_time_utc":"2020-01-01T08:00:00+00:00",
      "exit_time_utc":"2020-01-01T08:05:00+00:00",
      "direction":1,"pnl_r":0.5,"risk_price":1.0,"risk_atr":1.0
    }
    qa=_trade_qa([trade])
    assert qa["violations"]==[]

def test_family_registry_has_16_hypotheses():
    assert sum(len(v) for v in FAMILIES.values())==16
