"""Owner 26 Dec: NO stop loss + BIGGER take profits (target x F; M5: +$40 x F). Every trade held until its bigger target,
never reached = still open on 23 Dec (closed at the last price). Final version, max 5, confirm +$1. Floating equity hourly."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.bigger_tp as BT, research.late_entry as L
T0 = BT.T0.copy(); mt, h, l, sp, c = BT.mt, BT.h, BT.l, BT.sp, BT.m.c.to_numpy()
p, take = L.apply(X=1); B0 = T0[take].reset_index(drop=True); B0['pnl'] = p[take]
def run(F):
    T = B0.copy(); n = len(mt)
    for i, r in enumerate(T.itertuples()):
        td = (40.0 if r.eng == 'm5' or np.isnan(r.tgt) else abs(r.tgt - r.e)) * F; a = mt.searchsorted(r.t) + 1
        fav = (h[a:] - r.e) if r.d == 1 else (r.e - (l[a:] + sp[a:])); hit = np.nonzero(fav >= td)[0]
        if len(hit): T.at[i, 'pnl'] = td - 0.1; T.at[i, 'out'] = mt[a + hit[0]]
        else: T.at[i, 'pnl'] = (c[n - 1] - r.e) * r.d - (sp[n - 1] if r.d == -1 else 0); T.at[i, 'out'] = mt[n - 1]
    pend = []; keep = []
    for j, r in enumerate(T.itertuples()):
        pend = [o for o in pend if o > r.t]
        if len(pend) < 5: pend.append(r.out); keep.append(j)
    K = T.loc[keep]
    hours = pd.date_range('2026-01-02', mt[-1], freq='1h'); hi = mt.searchsorted(hours).clip(max=n - 1); eq = np.zeros(len(hours))
    for r in K.itertuples():
        a, b = np.searchsorted(hours, r.t), np.searchsorted(hours, r.out)
        if b > a: eq[a:b] += (c[hi[a:b]] - r.e) * r.d
        eq[b:] += r.pnl
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = K.groupby(K.out.dt.to_period('M')).pnl.sum()
    stuck = K[K.out == mt[-1]]
    return dict(net=round(K.pnl.sum()), trades=len(K), still_open=len(stuck), open_since=str(stuck.t.min())[:10] if len(stuck) else '-',
                drop_with_floating=round(dd), months=[round(v) for v in mo])
if __name__ == '__main__':
    for F in (1, 1.5, 2, 3): print(f'no stop, target x{F}:', run(F), flush=True)
# RESULT 26 Dec (0.01): x1 -494 / x1.5 +1,422 / x2 +1,873 / x3 +1,876; only 52-119 trades a year, 5 trades stuck open since Mar-Apr to 23 Dec, drop WITH floating $5,242-$5,611. Rejected.
