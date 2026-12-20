"""Owner 20 Dec 2026: $10K challenge must pass FAST (<= 2 weeks = 10 trading days). Target +8% ($800), daily loss 4% ($400),
max loss 10% ($1,000 below start). Start every trading day of 2026; daily closed P&L of the MIX parts x lot.
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/prop10k_speed.py"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import pandas as pd, numpy as np
import research.all_engines as A, research.day_stop as DS
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
base, L, G3, CH = A.engines()
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
M5 = [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in zip(r.t, r.out, r.pnl)]
E = {'main': base, 'legs': L, '3green': G3, 'chain': CH, 'M5': M5}
SETS = {'Full MIX': list(E), 'Without main': ['legs', '3green', 'chain', 'M5'], 'Without chain': ['main', 'legs', '3green', 'M5'],
        'Main alone': ['main']}
for name, parts in SETS.items():
    X = [q[:3] for n in parts for q in E[n]]
    s = pd.Series([q[2] for q in X], index=[pd.Timestamp(q[1]) for q in X]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0).to_numpy()
    for lot in (1, 2, 3, 4):
        p = d * lot; res = []
        for i in range(len(p)):
            eq = 0.0; out = None
            for k in range(i, len(p)):
                if p[k] <= -400: out = ('fail', k - i + 1); break
                eq += p[k]
                if eq <= -1000: out = ('fail', k - i + 1); break
                if eq >= 800: out = ('pass', k - i + 1); break
            res.append(out or ('open', None))
        n = len(res); ps = [x[1] for x in res if x[0] == 'pass']
        print(f"{name:14s} 0.0{lot}: pass {100*len(ps)/n:3.0f}% | pass in 10 days {100*sum(1 for x in ps if x <= 10)/n:3.0f}% | "
              f"fail {100*sum(1 for x in res if x[0]=='fail')/n:3.0f}% | median days {np.median(ps) if ps else 0:.0f} | worst day ${p.min():.0f}")
