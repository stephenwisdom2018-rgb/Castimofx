import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V
import research.owner_continue as C
m1 = A.load(); C.mh, C.ml, C.ms, C.mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
B = {5: O.bars(m1, 5), 15: O.bars(m1, 15)}; lines = O.make_lines(B[5]); kind = {round(x[1], 2): x[0] for x in lines}
sig = V.signals(B, lines, '2026-01-05', '2026-11-26')
sel = []; seen = set()
for s in sig:
    if kind.get(s['line']) == ('high' if s['d'] == 1 else 'low') and (s['time'], s['d']) not in seen: sel.append(s); seen.add((s['time'], s['d']))
for tp in (20, 30, 40):
    t = C.trade(sel, 10, tp); m = t.set_index('time').pnl.resample('ME').sum()
    print(tp, C.stats(t), [int(round(x)) for x in m])
