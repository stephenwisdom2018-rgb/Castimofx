"""Owner 24 Dec: 'entering early is the problem' + gross profit vs gross loss too close. Same trades (Ladder C engines,
research/mix_mid_2026.csv with d, e), SAME stop and exit, but enter only after CONFIRMATION: price first moves $X our
way (buy stop at e + X); if it hits the stop first the trade is skipped. Also the opposite idea: a better price (limit
$Y against). Uses the M1 path between entry and exit. 0.01, max 5 open."""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I
T = pd.read_csv('research/mix_mid_2026.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
m = I.load('data/XAUUSDb_M1_2025-12_2026-12.csv'); mt = m.index; h, l, sp = m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy()
mfe, mae = [], []
for r in T.itertuples():
    a, b = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
    if b <= a: mfe.append(0.0); mae.append(0.0); continue
    if r.d == 1: mfe.append(h[a:b].max() - r.e); mae.append(r.e - l[a:b].min())
    else: mfe.append(r.e - (l[a:b] + sp[a:b]).min()); mae.append((h[a:b] + sp[a:b]).max() - r.e)
T['mfe'], T['mae'] = mfe, mae
T.to_csv('research/mix_mid_2026_exc.csv', index=False)

def apply(X=0.0, Y=0.0, engs=None):
    p = T.pnl.to_numpy().copy(); take = np.ones(len(T), bool)
    sel = np.ones(len(T), bool) if engs is None else T.eng.isin(engs).to_numpy()
    if X:
        ok = T.mfe.to_numpy() >= X
        take &= ~sel | ok; p = np.where(sel & ok, p - X, p)
    if Y:
        ok = T.mae.to_numpy() >= Y
        take &= ~sel | ok; p = np.where(sel & ok, p + Y, p)
    return p, take

def score(p, take, cap=5):
    tt, oo = T.t.to_numpy(), T.out.to_numpy(); pend = []; keep = []
    for j in range(len(T)):
        if not take[j]: continue
        pend = [o for o in pend if o > tt[j]]
        if len(pend) < cap: pend.append(oo[j]); keep.append(j)
    K = pd.DataFrame({'o': oo[keep], 'p': p[keep]}).sort_values('o'); eq = K.p.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = K.groupby(K.o.dt.to_period('M')).p.sum()
    gp, gl = K.p[K.p > 0].sum(), -K.p[K.p < 0].sum()
    return dict(net=round(gp - gl), gross_p=round(gp), gross_l=round(gl), PF=round(gp / gl, 2), trades=len(K), drop=round(dd), green=int((mo > 0).sum()))

if __name__ == '__main__':
    print('now          ', score(*apply()))
    for X in (1, 2, 3, 5, 8, 10): print(f'confirm +${X:<3}', score(*apply(X=X)))
    for Y in (1, 2, 3, 5): print(f'better  -${Y:<3}', score(*apply(Y=Y)))
    for e in ('main', 'chain', 'm5', 'g3'):
        for X in (2, 5): print(e, f'confirm +{X}', score(*apply(X=X, engs=[e])))
