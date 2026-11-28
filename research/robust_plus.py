"""Robust vs Robust+ (+ 3-micro after main and zone stops): month, week, day report. Day rule, quality hours, 0.01. Arg: year."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.more_opps as O, research.day_stop as DS, research.day_stop_report as R, research.micro3_reentry as MR
for k, X in (('Robust', O.L(O.B, O.Bre)), ('Robust+', O.L(O.B, O.Bre + MR.EAZ + MR.MAIN))):
    kk = R.kept(X); s = pd.Series([q[2] for q in kk], index=[q[1] for q in kk]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W').sum(); m = d.resample('ME').sum()
    print(DS.Y, k, 'months', m.round().astype(int).tolist(), 'bestW', round(w.max()), 'worstW', round(w.min()),
          'bestD', round(d.max()), 'worstD', round(d.min()), 'green', round(100*(d>0).mean()), 'red', round(100*(d<0).mean()), flush=True)
