"""Owner 20 Dec 2026: $10K challenge test, FULL MIX at 0.02 (closed P&L per day, 2026).
Pass = +$800 (8%); fail = a day <= -$400 (4%) or balance <= $9,000 (10%). One start every Monday.
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/prop10k_challenge.py"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import pandas as pd, numpy as np
import research.all_engines as A, research.day_stop as DS
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
LOT = float(os.environ.get('LOT', '2'))
base, L, G3, CH = A.engines()
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
X = [q[:3] for q in base + L + G3 + CH] + [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in zip(r.t, r.out, r.pnl)]
s = pd.Series([q[2] for q in X], index=[pd.Timestamp(q[1]) for q in X]).sort_index()
d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0) * LOT
rows = []
for i, day in enumerate(d.index):
    if day.dayofweek != 0: continue
    bal = 10000.0; low = bal; res = 'open'; n = 0
    for k in range(i, len(d)):
        n += 1; p = d.iat[k]; bal += p; low = min(low, bal)
        if p <= -400: res = 'FAIL day'; break
        if bal <= 9000: res = 'FAIL max'; break
        if bal >= 10800: res = 'PASS'; break
    rows.append(dict(start=day.strftime('%d %b'), result=res, days=n, end=round(bal), lowest=round(low)))
t = pd.DataFrame(rows)
print(t.to_string(index=False))
ps = t[t.result == 'PASS']
print(f'starts {len(t)} | pass {len(ps)} | pass <= 10 days {(ps.days <= 10).sum()} | fail {t.result.str.startswith("FAIL").sum()} | '
      f'median days {ps.days.median():.0f} | lowest balance ${t.lowest.min()} | worst day ${d.min():.0f}')
