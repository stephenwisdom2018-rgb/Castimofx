"""Owner 20 Dec 2026: which parts of the MIX fit a $10K prop (4% day = $400, 10% max = $1,000) at 0.01? 2026 closed trades.
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/prop10k_subsets.py"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0,'.'); sys.argv=['x','2026']
import pandas as pd, numpy as np, itertools
import research.all_engines as A, research.day_stop as DS
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
base,L,G3,CH=A.engines()
m=I.load(os.environ['CASTIMO_FILES']); st=B.entries_piv(m,DS.S,DS.E,tf=5,piv=3)
r=OR.sim(m,st,sl=30,tp=999,trail=40,arm=40)
M5=[(pd.Timestamp(a),pd.Timestamp(b),float(p)) for a,b,p in zip(r.t,r.out,r.pnl)]
E={'main':base,'legs':L,'3green':G3,'chain':CH,'M5':M5}
rows=[]
for k in range(1,6):
  for c in itertools.combinations(E,k):
    X=[q[:3] for n in c for q in E[n]]
    s=pd.Series([q[2] for q in X],index=[pd.Timestamp(q[1]) for q in X]).sort_index()
    d=s.groupby(s.index.normalize()).sum().reindex(DS.DAYS,fill_value=0)
    eq=s.cumsum().to_numpy(); dd=-(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
    rows.append(dict(mix='+'.join(c),profit=round(s.sum()),worst_day=round(d.min()),days_below_300=int((d<-300).sum()),days_below_400=int((d<-400).sum()),drop=round(dd),red_months=int((d.resample('ME').sum()<0).sum())))
print(pd.DataFrame(rows).sort_values('profit',ascending=False).to_string(index=False))
