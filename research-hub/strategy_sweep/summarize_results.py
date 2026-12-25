#!/usr/bin/env python3
"""Print the strategy and combined-portfolio summary after the sweep."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd

def stats(frame, field):
    x=frame[field].dropna().to_numpy(float)
    if not len(x): return {'trades':0,'win_rate':None,'expectancy_r':None,'profit_factor':None,'net_r':0.0,'max_drawdown_r':0.0}
    pos=x[x>0].sum(); neg=-x[x<0].sum(); eq=x.cumsum(); peak=np.maximum.accumulate(np.r_[0,eq])
    return {'trades':len(x),'win_rate':float((x>0).mean()),'expectancy_r':float(x.mean()),'profit_factor':float(pos/neg) if neg else None,'net_r':float(x.sum()),'max_drawdown_r':float((peak[1:]-eq).max(initial=0))}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='reports/xauusd-method-sweep'); a=p.parse_args(); root=Path(a.input)
    m=pd.read_csv(root/'metrics.csv'); t=pd.read_csv(root/'combined_winners.csv')
    chosen=m[(m.period=='val')&(m.cost=='pnl_r_1_5x')&(m.trades>=300)&(m.expectancy_r>.05)&(m.pf>1.1)].sort_values('expectancy_r',ascending=False)
    print('VALIDATION CANDIDATES (1.5x spread stress)')
    print(chosen[['method_ids','rule','tf','trades','win_rate','expectancy_r','pf','net_r','max_dd_r']].to_string(index=False))
    result={}
    for tf, tf_frame in t.groupby('tf', sort=True):
        result[tf]={}
        for name,start,end in [('dev','2016-01-01','2023-01-01'),('val','2023-01-01','2025-01-01'),('lock','2025-01-01','2027-01-01')]:
            sub=tf_frame[(tf_frame.day_ny>=start)&(tf_frame.day_ny<end)]
            result[tf][name]=stats(sub,'pnl_r_1_5x')
    print(); print('COMBINED PORTFOLIOS BY TIMEFRAME (1.5x spread stress)')
    print(json.dumps(result,indent=2))
    (root/'combined_summary.json').write_text(json.dumps({'validation_candidates':chosen[['method_ids','rule','tf','trades','expectancy_r','pf']].to_dict('records'),'combined_portfolios_by_timeframe':result},indent=2))
if __name__=='__main__': main()
