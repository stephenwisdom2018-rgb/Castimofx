import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V, research.owner_grid as G, pandas as pd
m1 = A.load().loc['2026-08-01':]
B = {5: O.bars(m1, 5), 15: O.bars(m1, 15)}; sig = V.signals(B, O.make_lines(B[5]), '2026-10-01', '2026-11-26')
tr = V.simulate(m1, sig, 1e6, 1e6, 1e6); per = G.periods(tr, m1.index[-1])
m = m1.loc['2026-10-01':]
for tp in (20, 30, 40):
    cl, worst = G.run(m, per, 4.0, 10, tp)
    w = cl.set_index('time').pnl.resample('W-SUN').agg(['count', 'sum'])
    print(f'TP {tp}: orders {len(cl)} win% {round(100*(cl.pnl>0).mean())} net {round(cl.pnl.sum())} min_bal {round(worst)}')
    print('  weeks', [(i.strftime('%d %b'), int(r['count']), int(round(r['sum']))) for i, r in w.iterrows()])
