"""Owner 23 Dec 2026: where are the biggest losses, per engine of the full MIX? 2026 at 0.01, normal stops.
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/engine_losses.py"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import pandas as pd, numpy as np
import research.all_engines as A, research.day_stop as DS, research.micro3_reentry as MR, research.more_opps as O
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
base, L, G3, CH = A.engines()
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
src = {}
for nm, lst in (('main', MR.MAIN), ('E-A zone', MR.EAZ), ('zone micro', O.MZd), ('double bottom', MR.DB)):
    for x in lst: src[(pd.Timestamp(x[0]), pd.Timestamp(x[6]))] = nm
rows = [(src.get((pd.Timestamp(q[0]), pd.Timestamp(q[1])), '3-micro re-entry'), pd.Timestamp(q[0]), pd.Timestamp(q[1]), q[2]) for q in base]
rows += [('legs', pd.Timestamp(a), pd.Timestamp(b), p) for a, b, p in L]
rows += [('M5 3-green', pd.Timestamp(q[0]), pd.Timestamp(q[1]), q[2]) for q in G3]
rows += [('M5 chain', pd.Timestamp(q[0]), pd.Timestamp(q[1]), q[2]) for q in CH]
rows += [('M5 structure', pd.Timestamp(a), pd.Timestamp(b), p) for a, b, p in zip(r.t, r.out, r.pnl)]
df = pd.DataFrame(rows, columns=['eng', 't', 'x', 'pnl'])
def streak(s):
    b = c = 0
    for v in s:
        c = c + 1 if v < 0 else 0; b = max(b, c)
    return b
out = []
for e, g in df.groupby('eng'):
    g = g.sort_values('t'); d = g.groupby(g.x.dt.normalize()).pnl.sum()
    out.append(dict(engine=e, trades=len(g), win=round(100 * (g.pnl > 0).mean()), won=round(g.pnl[g.pnl > 0].sum()),
                    lost=round(g.pnl[g.pnl < 0].sum()), net=round(g.pnl.sum()), stops=int((g.pnl < 0).sum()),
                    worst_day=round(d.min()), max_losses_row=streak(g.pnl)))
print(pd.DataFrame(out).sort_values('lost').to_string(index=False))
tot = df.groupby(df.x.dt.normalize()).pnl.sum().sort_values().head(10)
print('\nworst 10 days (all engines):')
for d0, v in tot.items():
    g = df[df.x.dt.normalize() == d0].groupby('eng').pnl.sum().sort_values()
    print(f'{d0:%a %d %b}  ${v:6.0f}  ', ', '.join(f'{k} {v2:.0f}' for k, v2 in g.items() if v2 < 0))
df['h'] = df.t.dt.hour
print('\nby entry hour (server):', df.groupby('h').pnl.sum().round(0).to_dict())
