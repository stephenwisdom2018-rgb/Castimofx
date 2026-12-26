"""Owner 26 Dec: fresh $300 on the 1st of every month, to the month end (new ladder + lot plan), plan vs skip 25-50%."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I
DATA = {'2025': 'data/XAUUSDb_M1_2025-01_2025-08.csv', '2026': 'data/XAUUSDb_M1_2025-12_2026-12.csv'}
def lot(b): return 1 if b < 500 else (2 if b < 1500 else int(b // 500))
def lad(tt, oo, pp, en, S0, i0, i1):
    bal = S0; low = S0; pend = []; lim = tt[i1 - 1] if i1 > i0 else None
    for j in range(i0, i1):
        while pend and pend[0][0] <= tt[j]:
            bal += pend.pop(0)[1]; low = min(low, bal)
            if bal <= 0: return 0, low, True
        big = bal >= 500
        if not big and en[j] not in ('main', 'chain'): continue
        if len(pend) >= (5 if big else 3): continue
        pend.append((oo[j], pp[j] * lot(bal))); pend.sort(key=lambda q: q[0])
    for o, p in pend:
        if lim is not None and o > lim + np.timedelta64(1, 'D'): continue
        bal += p; low = min(low, bal)
        if bal <= 0: return 0, low, True
    return bal, low, False
for YR in ('2025', '2026'):
    T = pd.read_csv(f'research/mix_mid_{YR}.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
    m = I.load(DATA[YR]); mt = m.index; h, l, sp = m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy()
    mfe = []
    for r in T.itertuples():
        a, b = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
        mfe.append(0.0 if b <= a else (h[a:b].max() - r.e if r.d == 1 else r.e - (l[a:b] + sp[a:b]).min()))
    dH = m.h.groupby(m.index.normalize()).max(); dL = m.l.groupby(m.index.normalize()).min()
    H = dH.shift(1).reindex(T.t.dt.normalize()).to_numpy(); Lw = dL.shift(1).reindex(T.t.dt.normalize()).to_numpy()
    pos = np.where(T.d == 1, (T.e - Lw) / (H - Lw), (H - T.e) / (H - Lw)); P = T.pnl.to_numpy() - 1
    res = {}
    for lab, (lo, hi) in (('plan', (9, 9)), ('skip', (0.25, 0.5))):
        tk = (np.array(mfe) >= 1) & ~((pos > lo) & (pos < hi)); idx = np.nonzero(tk)[0]
        tt, oo, pp, en = T.t.to_numpy()[idx], T.out.to_numpy()[idx], P[idx], T.eng.to_numpy()[idx]
        for mo in pd.period_range(T.t.min(), T.t.max(), freq='M'):
            i0 = int(np.searchsorted(tt, np.datetime64(mo.start_time))); i1 = int(np.searchsorted(tt, np.datetime64(mo.end_time)))
            res.setdefault(str(mo), {})[lab] = lad(tt, oo, pp, en, 300, i0, i1)
    print(f'===== {YR}  month | plan end (low) | skip 25-50% end (low)')
    for k, v in res.items():
        a, b = v['plan'], v['skip']
        print(f"{k} | ${a[0]:,.0f} (${a[1]:,.0f}){' BLOWN' if a[2] else ''} | ${b[0]:,.0f} (${b[1]:,.0f}){' BLOWN' if b[2] else ''}")
# RESULTS 26 Dec: fresh $300/month. 2025 plan: Jun BLOWN, ends total 2,356; skip 25-50%: 0 blown, lowest $108 (May), total 1,988. 2026 plan: 0 blown, lowest $48 (Sep), ends total 13,897; skip: 0 blown, lowest $83 (Sep), total 14,136.
