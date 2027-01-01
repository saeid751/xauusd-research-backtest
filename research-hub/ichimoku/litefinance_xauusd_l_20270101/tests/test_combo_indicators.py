from pathlib import Path
import importlib.util
import numpy as np
import pandas as pd

P=Path(__file__).resolve().parents[1]/"github_runner"/"ichimoku_combo_diagnostic.py"
spec=importlib.util.spec_from_file_location("combo",P)
combo=importlib.util.module_from_spec(spec); spec.loader.exec_module(combo)

def sample():
    n=600
    idx=pd.date_range("2020-01-01",periods=n,freq="5min",tz="UTC")
    close=pd.Series(2000+np.cumsum(np.sin(np.arange(n)/9)*0.4+0.03),index=idx)
    return pd.DataFrame({"open":close-0.1,"high":close+0.5,"low":close-0.5,"close":close,
                         "tick_volume":100,"spread":20},index=idx)

def test_extra_indicators_and_filter_sets_are_well_formed():
    z=combo.extra_indicators(sample())
    for col in ["ema50","ema200","rsi14","adx14","pdi14","mdi14"]:
        assert col in z.columns
    long=combo.filters(z,"L"); short=combo.filters(z,"S")
    assert set(long)=={"BASE","EMA200","RSI_50_70_30_50","ADX20_DI","EMA_ADX","EMA_RSI","EMA_RSI_ADX"}
    assert long["BASE"].all() and short["BASE"].all()
    assert len(long["EMA_RSI_ADX"])==len(z)
