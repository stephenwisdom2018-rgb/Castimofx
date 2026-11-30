"""M1 breakout (owner_m1_breakout rules), best Oct-Nov setting stop $20 / target $7, over all 2026 (5 Jan - 25 Nov)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V, research.owner_m1_breakout as M
m1 = A.load(); M.mh, M.ml, M.ms, M.mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
B = {1: O.bars(m1, 1), 5: O.bars(m1, 5)}; lines = O.make_lines(B[1])
sig = V.signals_tf(B, lines, '2026-01-05', '2026-11-26', tfs=(1, 5))
sel = []; seen = set()
for s in sig:
    if s['kind'] == ('high' if s['d'] == 1 else 'low') and (s['time'], s['d']) not in seen: sel.append(s); seen.add((s['time'], s['d']))
t = M.trade(sel, 20, 7); print(M.stats(t))
g = t.set_index('time')
for i, r in g.pnl.resample('ME').agg(['count', 'sum', lambda x: (x > 0).mean()]).iterrows():
    print(i.strftime('%b'), int(r['count']), round(100 * r.iloc[2]), int(round(r['sum'])))
