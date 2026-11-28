"""Owner (28 Nov): 'get better opportunities'. Add one trade type at a time to Robust (day rule, quality hours, real fills,
0.01) and keep only what adds profit in BOTH 2026 and 2025. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.day_stop as DS, research.micro3_reentry as MR, research.day_stop_report as R
MZd = DS.MZd
def rep(X):
    k = R.kept(X); s = pd.Series([q[2] for q in k], index=[q[1] for q in k]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), MinBal=round(mb), WorstWk=round(w.min()), RedDays=round(100 * (d < 0).mean()))
def L(base, re_of, n=1): 
    out = [(pd.Timestamp(x[0]), pd.Timestamp(x[6]), x[1]) for x in base]
    for x in re_of: out += [(pd.Timestamp(t), pd.Timestamp(ex), p) for t, p, ex in MR.reentries([x], n, '2R', with_exit=True)]
    return sorted(x for x in out if DS.S <= str(x[0]) < DS.E)
B, Bre = MR.MAIN + MR.EAZ + MZd + MR.DB, MZd + MR.DB
V0 = {'Robust': L(B, Bre),
     '+ F-E zone': L(B + MR.FE, Bre),
     '+ F-E zone + its 3-micro': L(B + MR.FE, Bre + MR.FE),
     '+ 3-micro after zone stop': L(B, Bre + MR.EAZ),
     '+ 3-micro after main stop': L(B, Bre + MR.MAIN),
     '2 re-entries (not 1)': L(B, Bre, 2),
     '- double bottom': L(MR.MAIN + MR.EAZ + MZd, MZd),
     '- main': L(MR.EAZ + MZd + MR.DB, Bre),
     '- zone micro': L(MR.MAIN + MR.EAZ + MR.DB, MR.DB)}
V = {'Robust': L(B, Bre), '+ 3m after zone stop': L(B, Bre + MR.EAZ),
     '+ 3m zone + F-E + its 3m': L(B + MR.FE, Bre + MR.EAZ + MR.FE),
     '+ 3m zone + 3m main': L(B, Bre + MR.EAZ + MR.MAIN)}
if len(sys.argv) > 2: V = V0
if __name__ == "__main__":
  for k, X in V.items(): print(DS.Y, k, rep(X), flush=True)
