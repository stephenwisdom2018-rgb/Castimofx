"""Owner 26 Dec: range filter (skip entries in the middle of YESTERDAY's range, seen from our side) on 2025 and 2026.
The plan = no legs, max 5, new ladder, confirm +$1. Lists: research/mix_mid_{YR}.csv. 0.01; $300 any-day starts, lot plan."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I
DATA = {'2025': 'data/XAUUSDb_M1_2025-01_2025-08.csv', '2026': 'data/XAUUSDb_M1_2025-12_2026-12.csv'}
def lot(b): return 1 if b < 500 else (2 if b < 1500 else int(b // 500))
def lad(tt, oo, pp, en, S0, i0):
    bal = S0; low = S0; pend = []
    for j in range(i0, len(tt)):
        while pend and pend[0][0] <= tt[j]:
            bal += pend.pop(0)[1]; low = min(low, bal)
            if bal <= 0: return low, True
        big = bal >= 500
        if not big and en[j] not in ('main', 'chain'): continue
        if len(pend) >= (5 if big else 3): continue
        pend.append((oo[j], pp[j] * lot(bal))); pend.sort(key=lambda q: q[0])
    for o, p in pend:
        bal += p; low = min(low, bal)
        if bal <= 0: return low, True
    return low, False
for YR in ('2025', '2026'):
    T = pd.read_csv(f'research/mix_mid_{YR}.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
    m = I.load(DATA[YR]); mt = m.index; h, l, sp = m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy()
    mfe = []
    for r in T.itertuples():
        a, b = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
        mfe.append(0.0 if b <= a else (h[a:b].max() - r.e if r.d == 1 else r.e - (l[a:b] + sp[a:b]).min()))
    T['mfe'] = mfe
    dH = m.h.groupby(m.index.normalize()).max(); dL = m.l.groupby(m.index.normalize()).min()
    H = dH.shift(1).reindex(T.t.dt.normalize()).to_numpy(); Lw = dL.shift(1).reindex(T.t.dt.normalize()).to_numpy()
    pos = np.where(T.d == 1, (T.e - Lw) / (H - Lw), (H - T.e) / (H - Lw))
    ok1 = T.mfe.to_numpy() >= 1; P = T.pnl.to_numpy() - 1
    print(f'===== {YR}')
    for lab, (lo, hi) in (('Plan', (9, 9)), ('Skip 25-50%', (0.25, 0.5)), ('Skip 25-75%', (0.25, 0.75))):
        take = ok1 & ~((pos > lo) & (pos < hi))
        tt, oo = T.t.to_numpy(), T.out.to_numpy(); pend = []; keep = []
        for j in range(len(T)):
            if not take[j]: continue
            pend = [o for o in pend if o > tt[j]]
            if len(pend) < 5: pend.append(oo[j]); keep.append(j)
        K = pd.DataFrame({'o': oo[keep], 'p': P[keep]}).sort_values('o'); eq = K.p.cumsum().to_numpy()
        dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = K.groupby(K.o.dt.to_period('M')).p.sum()
        D = K.groupby(K.o.dt.normalize()).p.sum(); gp, gl = K.p[K.p > 0].sum(), -K.p[K.p < 0].sum()
        idx = np.nonzero(take)[0]; t2, o2, p2, e2 = tt[idx], oo[idx], P[idx], T.eng.to_numpy()[idx]
        starts = [int(np.searchsorted(t2, d)) for d in sorted(set(pd.to_datetime(t2).normalize()))]
        R = [lad(t2, o2, p2, e2, 300, i) for i in starts]; lows = np.array([r[0] for r in R])
        print(lab, dict(year=round(gp - gl), PF=round(gp / gl, 2), win=round(100 * (K.p > 0).mean()), drop=round(dd), safe=round(1.5 * dd), worst_day=round(D.min()),
              red_months=int((mo < 0).sum()), months=len(mo), blown300=f"{sum(r[1] for r in R)}/{len(R)}", lowest300=round(lows.min())), flush=True)
        print('   months:', ' '.join(f'{k.strftime("%b")} {v:+.0f}' for k, v in mo.items()))
# RESULTS 26 Dec (0.01): 2025 Feb-Jul plan +1,950 PF 1.34 drop 292, $300 2/127 blown | skip 25-50% +1,651 drop 230, 1/126 blown | skip 25-75% +1,179 drop 190, 0/109 blown lowest $64, 2 red months. 2026: plan +11,993 drop 389 | 25-50% +11,311 drop 279 | 25-75% +10,261 drop 281.
