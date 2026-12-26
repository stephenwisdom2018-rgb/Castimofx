"""Owner 26 Dec: after how many stop losses in a day should the bot stop new trades ('run away') to cut the drop?
Final version: new ladder (below $500 main + chain max 3, from $500 all, max 5) + confirm +$1 entries (research/late_entry.py).
N = losing trades closed today -> no new trades until midnight (open trades run). 0.01 and any-day $300 starts."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.late_entry as L
p, take = L.apply(X=1); T = L.T[take].reset_index(drop=True); P = p[take]
tt, oo, en = T.t.to_numpy(), T.out.to_numpy(), T.eng.to_numpy(); day = T.t.dt.normalize().to_numpy()
def lot(b): return 1 if b < 500 else (2 if b < 1500 else int(b // 500))
def sim(N, S0=None, i0=0):
    bal = S0 or 0.0; low = bal; pend = []; nloss = {}; res = []
    for j in range(i0, len(tt)):
        while pend and pend[0][0] <= tt[j]:
            o, q, d0 = pend.pop(0); bal += q; low = min(low, bal); res.append((o, q))
            if q < 0: d1 = np.datetime64(pd.Timestamp(o).normalize()); nloss[d1] = nloss.get(d1, 0) + 1
            if S0 and bal <= 0: return dict(blown=True, low=low)
        big = (bal >= 500) if S0 else True
        if not big and en[j] not in ('main', 'chain'): continue
        if len(pend) >= (5 if big else 3): continue
        if N and nloss.get(day[j], 0) >= N: continue
        sc = lot(bal) if S0 else 1
        pend.append((oo[j], P[j] * sc, day[j])); pend.sort(key=lambda q: q[0])
    for o, q, _ in pend:
        bal += q; low = min(low, bal); res.append((o, q))
        if S0 and bal <= 0: return dict(blown=True, low=low)
    if S0: return dict(blown=False, low=low)
    K = pd.DataFrame(res, columns=['o', 'p']).sort_values('o'); eq = K.p.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); dy = K.groupby(pd.to_datetime(K.o).dt.normalize()).p.sum()
    mo = K.groupby(pd.to_datetime(K.o).dt.to_period('M')).p.sum()
    return dict(year=round(K.p.sum()), drop=round(dd), worst_day=round(dy.min()), green=int((mo > 0).sum()))
if __name__ == '__main__':
    starts = [int(np.searchsorted(tt, d)) for d in sorted(set(day))]
    for N in (0, 2, 3, 4, 5, 6, 8, 10):
        a = sim(N); B = [sim(N, 300, i) for i in starts]; lows = np.array([b['low'] for b in B])
        print(f"N={N}|{a['year']}|{a['drop']}|{a['worst_day']}|{a['green']}|blown {sum(b['blown'] for b in B)}|lowest {lows.min():.0f}|<100 {(lows < 100).sum()}", flush=True)
# RESULTS 26 Dec (0.01 | drop | worst day | $300 any-day): none +11,993 / 389 / -169 / 0 blown, lowest $20;
#   stop after 2 losses +4,959, 7 blown; 3: +6,931, 7 blown; 4: +8,193, 3 blown; 5: +9,140, 15 blown; 6: +9,057, 4 blown;
#   8: +10,196, 0 blown, lowest $46 (drop 628); 10: +10,613, same lowest $20. -> no N helps; rejected.
