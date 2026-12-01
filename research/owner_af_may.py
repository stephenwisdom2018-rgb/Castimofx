"""Owner (1 Dec 2026): work on the WORST month (May 2026, fixed $30 stop, trail 10 after +20: 23 trades, -$1).
Trade list with features to see why the losers lost."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_af_run as R, research.owner_af_rebuy as RB
A.FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv'; m = A.load(); st = M.setups(m, '2026-01-05', '2026-11-26', **RB.K)
h1 = m.c.resample('60min').last().dropna(); e50 = h1.ewm(span=50).mean(); e200 = h1.ewm(span=200).mean()
m15 = m.resample('15min').agg(dict(h='max', l='min', c='last')).dropna(); atr = (m15.h - m15.l).rolling(14).mean()

def table(S, E):
    t = R.sim(m, st, sl=30, trail=10, arm=20); t = t[(t.t >= S) & (t.t < E)].merge(st, on='t')
    rows = []
    for r in t.itertuples():
        H = h1.loc[:r.t].iloc[-2]; a50 = e50.loc[:r.t].iloc[-2]; a200 = e200.loc[:r.t].iloc[-2]
        fut = m.loc[r.t:r.out]; mfe = ((fut.h.max() - r.e) if r.d == 1 else (r.e - fut.l.min()))
        rows.append(dict(t=r.t.strftime('%d %H:%M'), side='BUY' if r.d == 1 else 'SELL', how=r.how, pnl=round(r.pnl, 1),
                         EB=round(abs(r.E[1] - r.B[1]), 1), AC=round(abs(r.A[1] - r.C[1]), 1), BC=round(abs(r.B[1] - r.C[1]), 1),
                         h1=int(np.sign((H - a50) * r.d)), h1_200=int(np.sign((a50 - a200) * r.d)), atr=round(atr.loc[:r.t].iloc[-1], 1),
                         mins_E=int((r.t - r.E[2]).total_seconds() // 60), mfe=round(mfe, 1)))
    return pd.DataFrame(rows)

if __name__ == '__main__':
    pd.set_option('display.width', 200); print(table('2026-05-01', '2026-06-01').to_string())
